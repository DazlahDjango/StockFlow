from django.db import IntegrityError, transaction

from apps.common.exceptions import ConcurrencyError
from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.constants import WarehouseStatus, WarehouseType, WarehouseVisibility
from apps.warehouse.exceptions import WarehouseArchivedError, WarehouseCodeConflictError, WarehouseInactiveError, WarehouseNotFoundError, WarehouseSlugConflictError, WarehouseSuspendedError
from apps.warehouse.models import Warehouse
from apps.warehouse.services.audit.warehouse_audit import WarehouseAudit
from apps.warehouse.validators import normalize_code, normalize_slug


_EDITABLE_FIELDS = frozenset({
    "name", "description", "warehouse_type", "visibility",
    "address_line_1", "address_line_2", "city", "state", "postal_code", "country",
    "latitude", "longitude", "phone", "email", "contact_name",
    "timezone", "currency", "metadata",
})

_CODE_FIELDS = frozenset({"code", "slug"})


class WarehouseUpdateService:
    @staticmethod
    def _snapshot_fields(instance, field_names):
        return {name: getattr(instance, name, None) for name in field_names}

    @staticmethod
    @transaction.atomic
    def update_details(actor, *, warehouse, data, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.update")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        locked = Warehouse.objects.select_for_update().for_tenant(warehouse.tenant).filter(pk=warehouse.pk).first()
        if locked is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        if locked.status == WarehouseStatus.ARCHIVED:
            raise WarehouseArchivedError(details={"warehouse_id": str(locked.pk)})

        update_fields = []
        before = {}
        unknown = set(data.keys()) - _EDITABLE_FIELDS - _CODE_FIELDS
        if unknown:
            from apps.common.exceptions import DomainError
            raise DomainError("Unknown or non-editable warehouse fields.", details={"fields": sorted(unknown)})

        for field in _EDITABLE_FIELDS:
            if field in data and getattr(locked, field) != data[field]:
                before[field] = getattr(locked, field, None)
                setattr(locked, field, data[field])
                update_fields.append(field)

        for field in _CODE_FIELDS:
            if field in data:
                normalized = normalize_code(data[field]) if field == "code" else normalize_slug(data[field])
                if getattr(locked, field) != normalized:
                    before[field] = getattr(locked, field)
                    setattr(locked, field, normalized)
                    update_fields.append(field)

        if not update_fields:
            return locked

        locked.updated_by = actor.user
        update_fields.extend(["updated_by", "updated_at"])
        try:
            with transaction.atomic():
                locked.save(update_fields=update_fields)
        except IntegrityError:
            if "code" in update_fields and Warehouse.all_objects.filter(tenant=locked.tenant, code=locked.code).exclude(pk=locked.pk).exists():
                raise WarehouseCodeConflictError(details={"code": locked.code})
            if "slug" in update_fields and Warehouse.all_objects.filter(tenant=locked.tenant, slug=locked.slug).exclude(pk=locked.pk).exists():
                raise WarehouseSlugConflictError(details={"slug": locked.slug})
            raise ConcurrencyError("Warehouse update failed due to a concurrent write.")

        WarehouseAudit.record_warehouse(warehouse=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.warehouse_updated", before=before, request=request)
        return locked