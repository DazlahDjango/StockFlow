from decimal import Decimal

from django.db import transaction

from apps.common.exceptions import DomainError
from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.constants import CapacityUnit
from apps.warehouse.exceptions import CapacityExceededError, CapacityNotFoundError
from apps.warehouse.models import WarehouseCapacity


class CapacityEnforcementService:
    @staticmethod
    def get_record(*, warehouse, location=None, unit=CapacityUnit.UNIT, custom_unit=""):
        if warehouse is None:
            return None
        qs = WarehouseCapacity.objects.for_tenant(warehouse.tenant).for_warehouse(warehouse).filter(unit=unit, custom_unit=custom_unit, is_enabled=True, is_deleted=False)
        if location is not None:
            qs = qs.for_location(location)
        else:
            qs = qs.for_warehouse_level()
        return qs.first()

    @staticmethod
    def check(*, warehouse, location=None, unit=CapacityUnit.UNIT, custom_unit="", requested):
        record = CapacityEnforcementService.get_record(warehouse=warehouse, location=location, unit=unit, custom_unit=custom_unit)
        if record is None:
            return True
        amount = Decimal(str(requested))
        if amount < 0:
            raise DomainError("Requested capacity must be non-negative.", details={"requested": str(amount)})
        if (record.capacity - record.used) < amount:
            raise CapacityExceededError(details={"capacity": str(record.capacity), "used": str(record.used), "requested": str(amount)})
        return True

    @staticmethod
    @transaction.atomic
    def reserve(*, warehouse, location=None, unit=CapacityUnit.UNIT, custom_unit="", requested):
        record = CapacityEnforcementService.get_record(warehouse=warehouse, location=location, unit=unit, custom_unit=custom_unit)
        if record is None:
            return None
        locked = WarehouseCapacity.objects.select_for_update(of=("self",)).for_tenant(record.tenant).filter(pk=record.pk).first()
        if locked is None:
            raise CapacityNotFoundError(details={"capacity_id": str(record.pk)})
        amount = Decimal(str(requested))
        if amount < 0:
            raise DomainError("Requested capacity must be non-negative.", details={"requested": str(amount)})
        if (locked.capacity - locked.used) < amount:
            raise CapacityExceededError(details={"capacity": str(locked.capacity), "used": str(locked.used), "requested": str(amount)})
        locked.used = locked.used + amount
        locked.save(update_fields=["used", "updated_at"])
        return locked

    @staticmethod
    @transaction.atomic
    def release(*, warehouse, location=None, unit=CapacityUnit.UNIT, custom_unit="", requested):
        record = CapacityEnforcementService.get_record(warehouse=warehouse, location=location, unit=unit, custom_unit=custom_unit)
        if record is None:
            return None
        locked = WarehouseCapacity.objects.select_for_update(of=("self",)).for_tenant(record.tenant).filter(pk=record.pk).first()
        if locked is None:
            raise CapacityNotFoundError(details={"capacity_id": str(record.pk)})
        amount = Decimal(str(requested))
        if amount < 0:
            raise DomainError("Requested capacity must be non-negative.", details={"requested": str(amount)})
        new_used = locked.used - amount
        if new_used < 0:
            new_used = Decimal("0")
        locked.used = new_used
        locked.save(update_fields=["used", "updated_at"])
        return locked