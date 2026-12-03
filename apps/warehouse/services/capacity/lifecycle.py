from decimal import Decimal
from django.utils import timezone
from django.db import IntegrityError, transaction

from apps.common.exceptions import ConcurrencyError, DomainError
from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.constants import CapacityUnit
from apps.warehouse.exceptions import CapacityConflictError, CapacityNotFoundError, LocationNotFoundError, WarehouseNotFoundError
from apps.warehouse.models import Location, Warehouse, WarehouseCapacity
from apps.warehouse.services.audit.warehouse_audit import WarehouseAudit


class CapacityLifecycleService:
    @staticmethod
    @transaction.atomic
    def create(actor, *, warehouse, capacity, unit=CapacityUnit.UNIT, custom_unit="", location=None, notes="", metadata=None, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.capacity.manage")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        locked_warehouse = Warehouse.objects.select_for_update().for_tenant(warehouse.tenant).filter(pk=warehouse.pk).first()
        if locked_warehouse is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse.pk)})

        locked_location = None
        if location is not None:
            locked_location = Location.objects.select_for_update().for_warehouse(locked_warehouse).filter(pk=location.pk).first()
            if locked_location is None:
                raise LocationNotFoundError(details={"location_id": str(location.pk)})

        if unit == CapacityUnit.CUSTOM and not custom_unit:
            raise DomainError("Custom unit label is required when unit is custom.", details={"warehouse_id": str(locked_warehouse.pk)})

        capacity_value = Decimal(str(capacity))
        if capacity_value < 0:
            raise DomainError("Capacity must be non-negative.", details={"capacity": str(capacity_value)})

        if WarehouseCapacity.objects.for_tenant(locked_warehouse.tenant).for_warehouse(locked_warehouse).filter(
            location=locked_location, unit=unit, custom_unit=custom_unit
        ).exists():
            raise CapacityConflictError(details={"warehouse_id": str(locked_warehouse.pk), "location_id": str(locked_location.pk) if locked_location else None, "unit": unit})
        try:
            with transaction.atomic():
                record = WarehouseCapacity.objects.create(
                    tenant=locked_warehouse.tenant,
                    warehouse=locked_warehouse,
                    location=locked_location,
                    unit=unit,
                    custom_unit=custom_unit,
                    capacity=capacity_value,
                    used=Decimal("0"),
                    is_enabled=True,
                    notes=notes,
                    metadata=metadata or {},
                    created_by=actor.user,
                    updated_by=actor.user,
                )
        except IntegrityError:
            raise CapacityConflictError(details={"warehouse_id": str(locked_warehouse.pk), "location_id": str(locked_location.pk) if locked_location else None, "unit": unit})
        WarehouseAudit.record_capacity(capacity=record, actor=actor.user, tenant=locked_warehouse.tenant, event_code="warehouse.capacity_created", request=request)
        return record

    @staticmethod
    @transaction.atomic
    def update_limit(actor, *, capacity, new_capacity, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.capacity.manage")
        WarehouseAssertions.assert_capacity_in_tenant(actor, capacity)
        locked = WarehouseCapacity.objects.select_for_update(of=("self",)).for_tenant(capacity.tenant).filter(pk=capacity.pk).first()
        if locked is None:
            raise CapacityNotFoundError(details={"capacity_id": str(capacity.pk)})
        new_value = Decimal(str(new_capacity))
        if new_value < 0:
            raise DomainError("Capacity must be non-negative.", details={"capacity": str(new_value)})
        if new_value < locked.used:
            raise DomainError("New capacity cannot be lower than current used quantity.", details={"capacity": str(new_value), "used": str(locked.used)})
        if locked.capacity == new_value:
            return locked
        before = {"capacity": str(locked.capacity)}
        locked.capacity = new_value
        locked.updated_by = actor.user
        locked.save(update_fields=["capacity", "updated_by", "updated_at"])
        WarehouseAudit.record_capacity(capacity=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.capacity_updated", before=before, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def set_enabled(actor, *, capacity, enabled, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.capacity.manage")
        WarehouseAssertions.assert_capacity_in_tenant(actor, capacity)
        locked = WarehouseCapacity.objects.select_for_update(of=("self",)).for_tenant(capacity.tenant).filter(pk=capacity.pk).first()
        if locked is None:
            raise CapacityNotFoundError(details={"capacity_id": str(capacity.pk)})
        if locked.is_enabled == enabled:
            return locked
        before = {"is_enabled": locked.is_enabled}
        locked.is_enabled = enabled
        locked.updated_by = actor.user
        locked.save(update_fields=["is_enabled", "updated_by", "updated_at"])
        event = "warehouse.capacity_enabled" if enabled else "warehouse.capacity_disabled"
        WarehouseAudit.record_capacity(capacity=locked, actor=actor.user, tenant=locked.tenant, event_code=event, before=before, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def soft_delete(actor, *, capacity, reason="", request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.capacity.manage")
        WarehouseAssertions.assert_capacity_in_tenant(actor, capacity)
        locked = WarehouseCapacity.objects.select_for_update(of=("self",)).for_tenant(capacity.tenant).filter(pk=capacity.pk).first()
        if locked is None:
            raise CapacityNotFoundError(details={"capacity_id": str(capacity.pk)})
        if locked.used > 0:
            raise DomainError("Cannot delete a capacity record that still has allocated usage.", details={"used": str(locked.used)})
        before = {"is_deleted": locked.is_deleted}
        locked.is_deleted = True
        locked.deleted_at = timezone.now()
        locked.deleted_by = actor.user
        locked.updated_by = actor.user
        locked.save(update_fields=["is_deleted", "deleted_at", "deleted_by", "updated_by", "updated_at"])
        WarehouseAudit.record_capacity(capacity=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.capacity_deleted", before=before, metadata={"reason": reason} if reason else None, request=request)
        return locked