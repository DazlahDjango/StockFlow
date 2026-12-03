from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.common.exceptions import ConcurrencyError, DomainError
from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.constants import LOCATION_CODE_PREFIX, LOCATION_CODE_SEQUENCE_WIDTH, LOCATION_PATH_SEPARATOR, LocationCodeStrategy, LocationStatus, LocationType, WarehouseStatus
from apps.warehouse.exceptions import LocationArchivedError, LocationConflictError, LocationNotFoundError, LocationSlugConflictError, WarehouseArchivedError, WarehouseInactiveError, WarehouseNotFoundError
from apps.warehouse.models import Location, Warehouse
from apps.warehouse.services.audit.warehouse_audit import WarehouseAudit
from apps.warehouse.services.location.hierarchy import LocationHierarchyService
from apps.warehouse.validators import normalize_code, normalize_slug


_DEFAULT_FLAGS = (
    ("is_default_receiving", "warehouse.location_set_default"),
    ("is_default_dispatch", "warehouse.location_set_default"),
    ("is_default_returns", "warehouse.location_set_default"),
    ("is_default_quarantine", "warehouse.location_set_default"),
)


class LocationLifecycleService:
    @staticmethod
    def _generate_code(*, warehouse, parent, strategy):
        if strategy == LocationCodeStrategy.AUTO_HIERARCHICAL and parent is not None:
            prefix = f"{parent.code}{LOCATION_PATH_SEPARATOR}"
        elif strategy == LocationCodeStrategy.AUTO_SEQUENTIAL:
            prefix = f"{LOCATION_CODE_PREFIX}-"
        else:
            return None
        last = Location.all_objects.filter(warehouse=warehouse, code__startswith=prefix).order_by("-id").first()
        next_number = 1
        if last is not None:
            try:
                next_number = int(last.code[len(prefix):]) + 1
            except (ValueError, TypeError):
                next_number = 1
        return f"{prefix}{next_number:0{LOCATION_CODE_SEQUENCE_WIDTH}d}"

    @staticmethod
    def _generate_slug(*, warehouse, name, parent):
        base = normalize_slug(name) or "location"
        candidate = base
        suffix = 1
        while Location.all_objects.filter(warehouse=warehouse, slug=candidate).exists():
            suffix += 1
            candidate = f"{base}-{suffix}"
        return candidate

    @staticmethod
    @transaction.atomic
    def create(actor, *, warehouse, name, code=None, slug=None, location_type=LocationType.BIN, parent=None, description="", barcode="", is_pickable=True, is_receivable=True, metadata=None, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.create")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        locked_warehouse = Warehouse.objects.select_for_update().for_tenant(warehouse.tenant).filter(pk=warehouse.pk).first()
        if locked_warehouse is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        if locked_warehouse.status == WarehouseStatus.ARCHIVED:
            raise WarehouseArchivedError(details={"warehouse_id": str(locked_warehouse.pk)})
        if locked_warehouse.status != WarehouseStatus.ACTIVE:
            raise WarehouseInactiveError(details={"warehouse_id": str(locked_warehouse.pk), "status": locked_warehouse.status})

        parent_obj = None
        if parent is not None:
            parent_obj = Location.objects.for_tenant(locked_warehouse.tenant).for_warehouse(locked_warehouse).filter(pk=parent.pk).first()
            if parent_obj is None:
                raise LocationNotFoundError(details={"parent_id": str(parent.pk)})
            LocationHierarchyService.assert_valid_parent(warehouse=locked_warehouse, parent=parent_obj)

        settings = getattr(locked_warehouse, "settings", None)
        strategy = getattr(settings, "location_code_strategy", None) if settings is not None else None
        resolved_code = normalize_code(code) if code else LocationLifecycleService._generate_code(warehouse=locked_warehouse, parent=parent_obj, strategy=strategy)
        resolved_slug = normalize_slug(slug) if slug else LocationLifecycleService._generate_slug(warehouse=locked_warehouse, name=name, parent=parent_obj)
        if not resolved_code:
            raise DomainError("Location code could not be determined.", details={"strategy": str(strategy)})
        path = LocationHierarchyService.compute_path(parent=parent_obj, code=resolved_code)
        depth = LocationHierarchyService.compute_depth(parent=parent_obj)

        try:
            location = Location(
                tenant=locked_warehouse.tenant,
                warehouse=locked_warehouse,
                parent=parent_obj,
                code=resolved_code,
                slug=resolved_slug,
                name=name,
                description=description,
                location_type=location_type,
                status=LocationStatus.ACTIVE,
                path=path,
                depth=depth,
                barcode=barcode,
                is_pickable=is_pickable,
                is_receivable=is_receivable,
                metadata=metadata or {},
                created_by=actor.user,
                updated_by=actor.user,
            )
            with transaction.atomic():
                location.save()
        except IntegrityError:
            if Location.all_objects.filter(warehouse=locked_warehouse, code=resolved_code).exists():
                raise LocationConflictError("Location code already exists.", details={"code": resolved_code})
            if Location.all_objects.filter(warehouse=locked_warehouse, slug=resolved_slug).exists():
                raise LocationSlugConflictError(details={"slug": resolved_slug})
            raise ConcurrencyError("Location could not be created due to a concurrent write.")

        WarehouseAudit.record_location(location=location, actor=actor.user, tenant=locked_warehouse.tenant, event_code="warehouse.location_created", request=request)
        return location

    @staticmethod
    @transaction.atomic
    def move(actor, *, location, new_parent, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.move")
        WarehouseAssertions.assert_location_in_tenant(actor, location)
        locked = Location.objects.select_for_update().for_warehouse(location.warehouse).filter(pk=location.pk).first()
        if locked is None:
            raise LocationNotFoundError(details={"location_id": str(location.pk)})
        if locked.status == LocationStatus.ARCHIVED:
            raise LocationArchivedError(details={"location_id": str(locked.pk)})
        target_parent = None
        if new_parent is not None:
            target_parent = Location.objects.select_for_update().for_warehouse(locked.warehouse).filter(pk=new_parent.pk).first()
            if target_parent is None:
                raise LocationNotFoundError(details={"parent_id": str(new_parent.pk)})
        LocationHierarchyService.assert_valid_parent(warehouse=locked.warehouse, parent=target_parent, child=locked)
        before = {"parent_id": str(locked.parent_id) if locked.parent_id else None, "path": locked.path, "depth": locked.depth}
        LocationHierarchyService.recompute_subtree(root=locked, new_parent=target_parent, actor=actor)
        WarehouseAudit.record_location(location=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.location_moved", before=before, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def set_default(actor, *, location, flag, request=None):
        if flag not in {name for name, _ in _DEFAULT_FLAGS}:
            raise DomainError("Unknown default location flag.", details={"flag": flag})
        WarehouseAssertions.assert_policy(actor, "warehouse.location.set_default")
        WarehouseAssertions.assert_location_in_tenant(actor, location)
        locked = Location.objects.select_for_update().for_warehouse(location.warehouse).filter(pk=location.pk).first()
        if locked is None:
            raise LocationNotFoundError(details={"location_id": str(location.pk)})
        if locked.status == LocationStatus.ARCHIVED:
            raise LocationArchivedError(details={"location_id": str(locked.pk)})
        Location.objects.select_for_update().for_warehouse(locked.warehouse).filter(**{flag: True}).exclude(pk=locked.pk).update(**{flag: False, "updated_by": actor.user, "updated_at": timezone.now()})
        setattr(locked, flag, True)
        locked.updated_by = actor.user
        locked.save(update_fields=[flag, "updated_by", "updated_at"])
        WarehouseAudit.record_location(location=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.location_set_default", metadata={"flag": flag}, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def unset_default(actor, *, location, flag, request=None):
        if flag not in {name for name, _ in _DEFAULT_FLAGS}:
            raise DomainError("Unknown default location flag.", details={"flag": flag})
        WarehouseAssertions.assert_policy(actor, "warehouse.location.set_default")
        WarehouseAssertions.assert_location_in_tenant(actor, location)
        locked = Location.objects.select_for_update().for_warehouse(location.warehouse).filter(pk=location.pk).first()
        if locked is None:
            raise LocationNotFoundError(details={"location_id": str(location.pk)})
        if not getattr(locked, flag):
            raise DomainError("Location is not flagged as default for this role.", details={"flag": flag})
        setattr(locked, flag, False)
        locked.updated_by = actor.user
        locked.save(update_fields=[flag, "updated_by", "updated_at"])
        WarehouseAudit.record_location(location=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.location_unset_default", metadata={"flag": flag}, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def archive(actor, *, location, reason="", request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.archive")
        WarehouseAssertions.assert_location_in_tenant(actor, location)
        locked = Location.objects.select_for_update().for_warehouse(location.warehouse).filter(pk=location.pk).first()
        if locked is None:
            raise LocationNotFoundError(details={"location_id": str(location.pk)})
        if locked.children.filter(is_deleted=False).exists():
            raise DomainError("Location has active children and cannot be archived.", details={"location_id": str(locked.pk)})
        before = {"status": locked.status}
        locked.status = LocationStatus.ARCHIVED
        locked.updated_by = actor.user
        locked.save(update_fields=["status", "updated_by", "updated_at"])
        metadata = {"source": "lifecycle_archive"}
        if reason:
            metadata["reason"] = reason
        WarehouseAudit.record_location(location=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.location_archived", before=before, metadata=metadata, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def restore(actor, *, location, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.archive")
        WarehouseAssertions.assert_location_in_tenant(actor, location)
        locked = Location.all_objects.select_for_update().for_warehouse(location.warehouse).filter(pk=location.pk).first()
        if locked is None:
            raise LocationNotFoundError(details={"location_id": str(location.pk)})
        locked.is_deleted = False
        locked.deleted_at = None
        locked.deleted_by = None
        locked.status = LocationStatus.ACTIVE
        locked.updated_by = actor.user
        locked.save(update_fields=["is_deleted", "deleted_at", "deleted_by", "status", "updated_by", "updated_at"])
        WarehouseAudit.record_location(location=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.location_restored", request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def soft_delete(actor, *, location, reason="", request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.delete")
        WarehouseAssertions.assert_location_in_tenant(actor, location)
        locked = Location.objects.select_for_update().for_warehouse(location.warehouse).filter(pk=location.pk).first()
        if locked is None:
            raise LocationNotFoundError(details={"location_id": str(location.pk)})
        if locked.children.filter(is_deleted=False).exists():
            raise DomainError("Location has active children and cannot be deleted.", details={"location_id": str(locked.pk)})
        before = {"status": locked.status, "is_deleted": locked.is_deleted}
        locked.is_deleted = True
        locked.deleted_at = timezone.now()
        locked.deleted_by = actor.user
        locked.status = LocationStatus.ARCHIVED
        locked.updated_by = actor.user
        locked.save(update_fields=["is_deleted", "deleted_at", "deleted_by", "status", "updated_by", "updated_at"])
        WarehouseAudit.record_location(location=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.location_deleted", before=before, metadata={"reason": reason} if reason else None, request=request)
        return locked