from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.exceptions import CapacityNotFoundError
from apps.warehouse.models import WarehouseCapacity


class CapacityQueryService:
    @staticmethod
    def get(actor, *, capacity_id, tenant, include_deleted=False):
        WarehouseAssertions.assert_policy(actor, "warehouse.capacity.view")
        WarehouseAssertions.assert_tenant(actor, tenant.pk)
        qs = WarehouseCapacity.all_objects if include_deleted else WarehouseCapacity.objects
        record = qs.for_tenant(tenant).filter(pk=capacity_id).first()
        if record is None:
            raise CapacityNotFoundError(details={"capacity_id": str(capacity_id)})
        return record

    @staticmethod
    def list_for_warehouse(actor, *, warehouse, unit=None, include_location=True, include_deleted=False):
        WarehouseAssertions.assert_policy(actor, "warehouse.capacity.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        qs = WarehouseCapacity.all_objects if include_deleted else WarehouseCapacity.objects
        qs = qs.for_tenant(warehouse.tenant).for_warehouse(warehouse)
        if unit is not None:
            qs = qs.for_unit(unit)
        if not include_location:
            qs = qs.for_warehouse_level()
        return qs.detailed().oldest_first()

    @staticmethod
    def list_for_location(actor, *, warehouse, location, include_deleted=False):
        WarehouseAssertions.assert_policy(actor, "warehouse.capacity.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        WarehouseAssertions.assert_location_in_warehouse(actor, location, warehouse)
        qs = WarehouseCapacity.all_objects if include_deleted else WarehouseCapacity.objects
        return qs.for_tenant(warehouse.tenant).for_warehouse(warehouse).for_location(location).detailed()

    @staticmethod
    def utilization(actor, *, warehouse):
        WarehouseAssertions.assert_policy(actor, "warehouse.capacity.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        rows = WarehouseCapacity.objects.for_tenant(warehouse.tenant).for_warehouse(warehouse).filter(is_enabled=True, is_deleted=False)
        return [
            {
                "capacity_id": str(row.pk),
                "location_id": str(row.location_id) if row.location_id else None,
                "unit": row.unit,
                "custom_unit": row.custom_unit,
                "capacity": str(row.capacity),
                "used": str(row.used),
                "remaining": str(row.capacity - row.used),
                "utilization_ratio": float((row.used / row.capacity) if row.capacity > 0 else 0),
            }
            for row in rows
        ]