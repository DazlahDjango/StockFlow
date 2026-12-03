from django.db import IntegrityError, transaction

from apps.common.exceptions import ConcurrencyError, DomainError
from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.constants import LocationStatus
from apps.warehouse.exceptions import LocationArchivedError, LocationConflictError, LocationNotFoundError, LocationSlugConflictError
from apps.warehouse.models import Location
from apps.warehouse.services.audit.warehouse_audit import WarehouseAudit
from apps.warehouse.validators import normalize_code, normalize_slug


_EDITABLE_FIELDS = frozenset({
    "name", "description", "location_type", "barcode",
    "is_pickable", "is_receivable", "sort_order", "metadata",
})

_CODE_FIELDS = frozenset({"code", "slug"})


class LocationUpdateService:
    @staticmethod
    @transaction.atomic
    def update(actor, *, location, data, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.update")
        WarehouseAssertions.assert_location_in_tenant(actor, location)
        locked = Location.objects.select_for_update().for_warehouse(location.warehouse).filter(pk=location.pk).first()
        if locked is None:
            raise LocationNotFoundError(details={"location_id": str(location.pk)})
        if locked.status == LocationStatus.ARCHIVED:
            raise LocationArchivedError(details={"location_id": str(locked.pk)})

        unknown = set(data.keys()) - _EDITABLE_FIELDS - _CODE_FIELDS
        if unknown:
            raise DomainError("Unknown or non-editable location fields.", details={"fields": sorted(unknown)})

        before = {}
        update_fields = []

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
            if "code" in update_fields and Location.all_objects.filter(warehouse=locked.warehouse, code=locked.code).exclude(pk=locked.pk).exists():
                raise LocationConflictError("Location code already exists.", details={"code": locked.code})
            if "slug" in update_fields and Location.all_objects.filter(warehouse=locked.warehouse, slug=locked.slug).exclude(pk=locked.pk).exists():
                raise LocationSlugConflictError(details={"slug": locked.slug})
            raise ConcurrencyError("Location update failed due to a concurrent write.")

        WarehouseAudit.record_location(
            location=locked,
            actor=actor.user,
            tenant=locked.tenant,
            event_code="warehouse.location_updated",
            before=before,
            request=request,
        )
        return locked

    @staticmethod
    @transaction.atomic
    def change_status(actor, *, location, new_status, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.update")
        WarehouseAssertions.assert_location_in_tenant(actor, location)
        locked = Location.objects.select_for_update().for_warehouse(location.warehouse).filter(pk=location.pk).first()
        if locked is None:
            raise LocationNotFoundError(details={"location_id": str(location.pk)})
        if locked.status == new_status:
            return locked
        allowed_transitions = {
            LocationStatus.ACTIVE: {LocationStatus.INACTIVE, LocationStatus.BLOCKED},
            LocationStatus.INACTIVE: {LocationStatus.ACTIVE, LocationStatus.ARCHIVED},
            LocationStatus.BLOCKED: {LocationStatus.ACTIVE, LocationStatus.INACTIVE, LocationStatus.ARCHIVED},
            LocationStatus.ARCHIVED: {LocationStatus.ACTIVE},
        }
        if new_status not in allowed_transitions.get(locked.status, set()):
            from apps.common.exceptions import InvalidStateTransition
            raise InvalidStateTransition(
                "Invalid location status transition.",
                details={"current": locked.status, "target": new_status},
            )
        before = {"status": locked.status}
        locked.status = new_status
        locked.updated_by = actor.user
        locked.save(update_fields=["status", "updated_by", "updated_at"])
        WarehouseAudit.record_location(
            location=locked,
            actor=actor.user,
            tenant=locked.tenant,
            event_code="warehouse.location_updated",
            before=before,
            metadata={"change": "status", "target": new_status},
            request=request,
        )
        return locked