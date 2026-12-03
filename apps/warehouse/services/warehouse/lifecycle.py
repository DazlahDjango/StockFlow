from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.common.exceptions import ConcurrencyError, DomainError
from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.constants import WarehouseCodeStrategy, WarehouseStatus
from apps.warehouse.exceptions import WarehouseArchivedError, WarehouseCodeConflictError, WarehouseInactiveError, WarehouseNotFoundError, WarehouseSlugConflictError, WarehouseStateTransitionError, WarehouseSuspendedError
from apps.warehouse.models import Location, Warehouse, WarehouseSettings
from apps.warehouse.services.audit.warehouse_audit import WarehouseAudit
from apps.warehouse.validators import normalize_code, normalize_slug


_TRANSITIONS = {
    WarehouseStatus.DRAFT: frozenset({WarehouseStatus.ACTIVE, WarehouseStatus.ARCHIVED}),
    WarehouseStatus.ACTIVE: frozenset({WarehouseStatus.INACTIVE, WarehouseStatus.SUSPENDED, WarehouseStatus.ARCHIVED}),
    WarehouseStatus.INACTIVE: frozenset({WarehouseStatus.ACTIVE, WarehouseStatus.ARCHIVED}),
    WarehouseStatus.SUSPENDED: frozenset({WarehouseStatus.ACTIVE, WarehouseStatus.ARCHIVED}),
    WarehouseStatus.ARCHIVED: frozenset({WarehouseStatus.DRAFT}),
}


class WarehouseLifecycleService:
    @staticmethod
    def _assert_transition(current, target):
        if current == target:
            raise WarehouseStateTransitionError("Warehouse is already in the requested status.", details={"current": current, "target": target})
        allowed = _TRANSITIONS.get(current, frozenset())
        if target not in allowed:
            raise WarehouseStateTransitionError("Invalid warehouse state transition.", details={"current": current, "target": target})

    @staticmethod
    def _generate_code(tenant, *, strategy):
        if strategy != WarehouseCodeStrategy.AUTO_SEQUENTIAL:
            return None
        from apps.warehouse.constants import WAREHOUSE_CODE_PREFIX, WAREHOUSE_CODE_SEQUENCE_WIDTH
        prefix = f"{WAREHOUSE_CODE_PREFIX}-"
        last = Warehouse.all_objects.filter(tenant=tenant, code__startswith=prefix).order_by("-id").first()
        next_number = 1
        if last is not None:
            try:
                next_number = int(last.code[len(prefix):]) + 1
            except (ValueError, TypeError):
                next_number = 1
        return f"{prefix}{next_number:0{WAREHOUSE_CODE_SEQUENCE_WIDTH}d}"

    @staticmethod
    def _generate_slug(tenant, name, *, exclude_pk=None):
        base = normalize_slug(name) or "warehouse"
        candidate = base
        suffix = 1
        qs = Warehouse.all_objects.filter(tenant=tenant, slug=candidate)
        if exclude_pk is not None:
            qs = qs.exclude(pk=exclude_pk)
        while qs.exists():
            suffix += 1
            candidate = f"{base}-{suffix}"
            qs = Warehouse.all_objects.filter(tenant=tenant, slug=candidate)
            if exclude_pk is not None:
                qs = qs.exclude(pk=exclude_pk)
        return candidate

    @staticmethod
    @transaction.atomic
    def create(actor, *, tenant, name, code=None, slug=None, warehouse_type=None, description="", address_line_1="", address_line_2="", city="", state="", postal_code="", country="", phone="", email="", contact_name="", timezone="", currency="", metadata=None, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.create")
        WarehouseAssertions.assert_tenant(actor, tenant.pk)

        strategy = WarehouseCodeStrategy.AUTO_SEQUENTIAL if not code else WarehouseCodeStrategy.MANUAL
        resolved_code = normalize_code(code) if code else WarehouseLifecycleService._generate_code(tenant, strategy=strategy)
        resolved_slug = normalize_slug(slug) if slug else WarehouseLifecycleService._generate_slug(tenant, name)

        try:
            warehouse = Warehouse(
                tenant=tenant,
                code=resolved_code,
                slug=resolved_slug,
                name=name,
                description=description,
                status=WarehouseStatus.DRAFT,
                code_strategy=strategy,
                address_line_1=address_line_1,
                address_line_2=address_line_2,
                city=city,
                state=state,
                postal_code=postal_code,
                country=country,
                phone=phone,
                email=email,
                contact_name=contact_name,
                timezone=timezone,
                currency=currency,
                metadata=metadata or {},
                created_by=actor.user,
                updated_by=actor.user,
            )
            if warehouse_type is not None:
                warehouse.warehouse_type = warehouse_type
            with transaction.atomic():
                warehouse.save()
        except IntegrityError:
            if Warehouse.all_objects.filter(tenant=tenant, code=resolved_code).exists():
                raise WarehouseCodeConflictError(details={"code": resolved_code})
            if Warehouse.all_objects.filter(tenant=tenant, slug=resolved_slug).exists():
                raise WarehouseSlugConflictError(details={"slug": resolved_slug})
            raise ConcurrencyError("Warehouse could not be created due to a concurrent write.")

        settings = WarehouseSettings.objects.create(tenant=tenant, warehouse=warehouse, created_by=actor.user, updated_by=actor.user)

        WarehouseAudit.record_warehouse(warehouse=warehouse, actor=actor.user, tenant=tenant, event_code="warehouse.warehouse_created", request=request)
        WarehouseAudit.record_settings(settings=settings, actor=actor.user, tenant=tenant, event_code="warehouse.settings_created", request=request)
        return warehouse

    @staticmethod
    @transaction.atomic
    def activate(actor, *, warehouse, request=None):
        locked = Warehouse.objects.select_for_update().for_tenant(warehouse.tenant).filter(pk=warehouse.pk).first()
        if locked is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.activate", target_user_id=None)
        WarehouseAssertions.assert_warehouse_in_tenant(actor, locked)
        WarehouseLifecycleService._assert_transition(locked.status, WarehouseStatus.ACTIVE)
        before = {"status": locked.status}
        locked.status = WarehouseStatus.ACTIVE
        locked.activated_at = timezone.now()
        locked.suspended_at = None
        locked.updated_by = actor.user
        locked.save(update_fields=["status", "activated_at", "suspended_at", "updated_by", "updated_at"])
        WarehouseAudit.record_warehouse(warehouse=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.warehouse_activated", before=before, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def deactivate(actor, *, warehouse, request=None):
        locked = Warehouse.objects.select_for_update().for_tenant(warehouse.tenant).filter(pk=warehouse.pk).first()
        if locked is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.update")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, locked)
        WarehouseLifecycleService._assert_transition(locked.status, WarehouseStatus.INACTIVE)
        before = {"status": locked.status}
        locked.status = WarehouseStatus.INACTIVE
        locked.updated_by = actor.user
        locked.save(update_fields=["status", "updated_by", "updated_at"])
        WarehouseAudit.record_warehouse(warehouse=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.warehouse_deactivated", before=before, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def suspend(actor, *, warehouse, request=None):
        locked = Warehouse.objects.select_for_update().for_tenant(warehouse.tenant).filter(pk=warehouse.pk).first()
        if locked is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.suspend")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, locked)
        WarehouseLifecycleService._assert_transition(locked.status, WarehouseStatus.SUSPENDED)
        before = {"status": locked.status}
        locked.status = WarehouseStatus.SUSPENDED
        locked.suspended_at = timezone.now()
        locked.updated_by = actor.user
        locked.save(update_fields=["status", "suspended_at", "updated_by", "updated_at"])
        WarehouseAudit.record_warehouse(warehouse=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.warehouse_suspended", before=before, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def resume(actor, *, warehouse, request=None):
        locked = Warehouse.objects.select_for_update().for_tenant(warehouse.tenant).filter(pk=warehouse.pk).first()
        if locked is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.activate")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, locked)
        if locked.status != WarehouseStatus.SUSPENDED:
            raise WarehouseStateTransitionError("Warehouse is not suspended.", details={"current": locked.status})
        before = {"status": locked.status}
        locked.status = WarehouseStatus.ACTIVE
        locked.suspended_at = None
        locked.updated_by = actor.user
        locked.save(update_fields=["status", "suspended_at", "updated_by", "updated_at"])
        WarehouseAudit.record_warehouse(warehouse=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.warehouse_resumed", before=before, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def archive(actor, *, warehouse, reason="", request=None):
        locked = Warehouse.objects.select_for_update().for_tenant(warehouse.tenant).filter(pk=warehouse.pk).first()
        if locked is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.archive")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, locked)
        WarehouseLifecycleService._assert_transition(locked.status, WarehouseStatus.ARCHIVED)
        before = {"status": locked.status}
        locked.status = WarehouseStatus.ARCHIVED
        locked.archived_at = timezone.now()
        locked.is_default = False
        locked.updated_by = actor.user
        locked.save(update_fields=["status", "archived_at", "is_default", "updated_by", "updated_at"])
        WarehouseAudit.record_warehouse(warehouse=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.warehouse_archived", before=before, metadata={"reason": reason} if reason else None, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def restore(actor, *, warehouse, request=None):
        locked = Warehouse.all_objects.select_for_update().filter(tenant=warehouse.tenant, pk=warehouse.pk, is_deleted=True).first()
        if locked is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.restore")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, locked)
        locked.is_deleted = False
        locked.deleted_at = None
        locked.deleted_by = None
        locked.status = WarehouseStatus.DRAFT
        locked.archived_at = None
        locked.updated_by = actor.user
        locked.save(update_fields=["is_deleted", "deleted_at", "deleted_by", "status", "archived_at", "updated_by", "updated_at"])
        WarehouseAudit.record_warehouse(warehouse=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.warehouse_restored", request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def soft_delete(actor, *, warehouse, reason="", request=None):
        locked = Warehouse.objects.select_for_update().for_tenant(warehouse.tenant).filter(pk=warehouse.pk).first()
        if locked is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.delete")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, locked)
        active_locations = Location.objects.for_warehouse(locked).filter(is_deleted=False).exists()
        if active_locations:
            raise DomainError("Warehouse has active locations and cannot be deleted.", details={"warehouse_id": str(locked.pk)})
        before = {"status": locked.status, "is_deleted": locked.is_deleted}
        locked.is_deleted = True
        locked.deleted_at = timezone.now()
        locked.deleted_by = actor.user
        locked.is_default = False
        locked.status = WarehouseStatus.ARCHIVED
        locked.archived_at = timezone.now()
        locked.updated_by = actor.user
        locked.save(update_fields=["is_deleted", "deleted_at", "deleted_by", "status", "archived_at", "is_default", "updated_by", "updated_at"])
        WarehouseAudit.record_warehouse(warehouse=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.warehouse_deleted", before=before, metadata={"reason": reason} if reason else None, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def set_default(actor, *, warehouse, request=None):
        locked = Warehouse.objects.select_for_update().for_tenant(warehouse.tenant).filter(pk=warehouse.pk).first()
        if locked is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.set_default")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, locked)
        if locked.is_default:
            from apps.warehouse.exceptions import WarehouseAlreadyDefaultError
            raise WarehouseAlreadyDefaultError(details={"warehouse_id": str(locked.pk)})
        if locked.status not in (WarehouseStatus.ACTIVE,):
            raise WarehouseInactiveError(details={"status": locked.status})
        Warehouse.objects.select_for_update().for_tenant(locked.tenant).filter(is_default=True).exclude(pk=locked.pk).update(is_default=False, updated_at=timezone.now(), updated_by=actor.user)
        locked.is_default = True
        locked.updated_by = actor.user
        locked.save(update_fields=["is_default", "updated_by", "updated_at"])
        WarehouseAudit.record_warehouse(warehouse=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.warehouse_set_default", request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def unset_default(actor, *, warehouse, request=None):
        locked = Warehouse.objects.select_for_update().for_tenant(warehouse.tenant).filter(pk=warehouse.pk).first()
        if locked is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.set_default")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, locked)
        if not locked.is_default:
            raise DomainError("Warehouse is not the current tenant default.", details={"warehouse_id": str(locked.pk)})
        locked.is_default = False
        locked.updated_by = actor.user
        locked.save(update_fields=["is_default", "updated_by", "updated_at"])
        WarehouseAudit.record_warehouse(warehouse=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.warehouse_unset_default", request=request)
        return locked