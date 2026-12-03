from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.exceptions import LocationNotFoundError, WarehouseNotFoundError
from apps.warehouse.models import Location, Warehouse


class LocationQueryService:
    @staticmethod
    def get(actor, *, warehouse, location_id, include_deleted=False):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        qs = Location.all_objects if include_deleted else Location.objects
        try:
            location = qs.for_tenant(warehouse.tenant).for_warehouse(warehouse).filter(pk=location_id).first()
        except (ValueError, TypeError):
            location = None
        if location is None:
            raise LocationNotFoundError(details={"location_id": str(location_id)})
        return location

    @staticmethod
    def get_by_code(actor, *, warehouse, code, include_deleted=False):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        qs = Location.all_objects if include_deleted else Location.objects
        location = qs.for_tenant(warehouse.tenant).for_warehouse(warehouse).by_code(code).first()
        if location is None:
            raise LocationNotFoundError(details={"code": code})
        return location

    @staticmethod
    def get_by_barcode(actor, *, warehouse, barcode):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        location = Location.objects.for_tenant(warehouse.tenant).for_warehouse(warehouse).by_barcode(barcode).first()
        if location is None:
            raise LocationNotFoundError(details={"barcode": barcode})
        return location

    @staticmethod
    def list(actor, *, warehouse, status=None, location_type=None, parent=None, search=None, include_deleted=False):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        qs = Location.all_objects if include_deleted else Location.objects
        qs = qs.for_tenant(warehouse.tenant).for_warehouse(warehouse)
        if status is not None:
            qs = qs.for_status(status)
        if location_type is not None:
            qs = qs.for_type(location_type)
        if parent is not None:
            qs = qs.children_of(parent)
        if search is not None:
            qs = qs.search(search)
        return qs.detailed().order_by("path", "sort_order", "code")

    @staticmethod
    def tree(actor, *, warehouse):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        return Location.objects.for_tenant(warehouse.tenant).for_warehouse(warehouse).tree_for_warehouse(warehouse)

    @staticmethod
    def defaults(actor, *, warehouse):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        base = Location.objects.for_tenant(warehouse.tenant).for_warehouse(warehouse).active()
        return {
            "receiving": base.default_receiving().first(),
            "dispatch": base.default_dispatch().first(),
            "returns": base.default_returns().first(),
            "quarantine": base.default_quarantine().first(),
        }

    @staticmethod
    def count(actor, *, warehouse):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        return Location.objects.for_tenant(warehouse.tenant).for_warehouse(warehouse).filter(is_deleted=False).count()

    @staticmethod
    def leaf_locations(actor, *, warehouse):
        WarehouseAssertions.assert_policy(actor, "warehouse.location.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        return Location.objects.for_tenant(warehouse.tenant).for_warehouse(warehouse).leaf_nodes()