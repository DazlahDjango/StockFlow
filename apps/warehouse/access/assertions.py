from apps.accounts.access.assertions import Assertions as AccountAssertions
from apps.warehouse.exceptions import WarehousePermissionDenied

__all__ = ["WarehouseAssertions"]


class WarehouseAssertions:
    @staticmethod
    def assert_tenant(actor, tenant_id):
        AccountAssertions.assert_same_tenant(actor, tenant_id)
        return actor

    @staticmethod
    def assert_policy(actor, policy_code, *, target_user_id=None):
        return AccountAssertions.assert_policy(actor, policy_code, target_user_id=target_user_id)

    @staticmethod
    def assert_warehouse_in_tenant(actor, warehouse):
        if warehouse is None:
            raise WarehousePermissionDenied("Warehouse is required.")
        AccountAssertions.assert_same_tenant(actor, warehouse.tenant_id)
        return actor

    @staticmethod
    def assert_location_in_tenant(actor, location):
        if location is None:
            raise WarehousePermissionDenied("Location is required.")
        AccountAssertions.assert_same_tenant(actor, location.tenant_id)
        return actor

    @staticmethod
    def assert_location_in_warehouse(actor, location, warehouse):
        if location is None:
            raise WarehousePermissionDenied("Location is required.")
        if warehouse is None:
            raise WarehousePermissionDenied("Warehouse is required.")
        if location.warehouse_id != warehouse.pk:
            raise WarehousePermissionDenied("Location does not belong to the target warehouse.")
        AccountAssertions.assert_same_tenant(actor, location.tenant_id)
        AccountAssertions.assert_same_tenant(actor, warehouse.tenant_id)
        return actor

    @staticmethod
    def assert_settings_in_tenant(actor, settings):
        if settings is None:
            raise WarehousePermissionDenied("Warehouse settings are required.")
        AccountAssertions.assert_same_tenant(actor, settings.tenant_id)
        return actor

    @staticmethod
    def assert_capacity_in_tenant(actor, capacity):
        if capacity is None:
            raise WarehousePermissionDenied("Capacity record is required.")
        AccountAssertions.assert_same_tenant(actor, capacity.tenant_id)
        return actor

    @staticmethod
    def assert_assignment_in_tenant(actor, assignment):
        if assignment is None:
            raise WarehousePermissionDenied("Assignment is required.")
        AccountAssertions.assert_same_tenant(actor, assignment.tenant_id)
        return actor

    @staticmethod
    def assert_warehouse_scope(actor, warehouse):
        if warehouse is None:
            raise WarehousePermissionDenied("Warehouse is required.")
        assigned_ids = getattr(actor, "warehouse_ids", None)
        if assigned_ids is None:
            return actor
        if warehouse.pk not in assigned_ids:
            raise WarehousePermissionDenied("Actor is not assigned to the target warehouse.")
        return actor

    @staticmethod
    def assert_location_scope(actor, location):
        if location is None:
            raise WarehousePermissionDenied("Location is required.")
        return WarehouseAssertions.assert_warehouse_scope(actor, location.warehouse)

    @staticmethod
    def assert_warehouse_active(warehouse):
        if warehouse is None:
            raise WarehousePermissionDenied("Warehouse is required.")
        if not warehouse.is_active_state:
            raise WarehousePermissionDenied("Warehouse is not active.")

    @staticmethod
    def assert_warehouse_mutable(warehouse):
        if warehouse is None:
            raise WarehousePermissionDenied("Warehouse is required.")
        if not warehouse.is_mutable_state:
            raise WarehousePermissionDenied("Warehouse is not mutable in its current status.")

    @staticmethod
    def assert_location_mutable(location):
        if location is None:
            raise WarehousePermissionDenied("Location is required.")
        if not location.is_mutable_state:
            raise WarehousePermissionDenied("Location is not mutable in its current status.")

    @staticmethod
    def assert_parent_chain(location, parent):
        from apps.warehouse.validators import validate_location_parent_chain
        validate_location_parent_chain(location, parent)

    @staticmethod
    def assert_assignment_user_matches_tenant(assignment, user_tenant_id):
        if assignment is None:
            raise WarehousePermissionDenied("Assignment is required.")
        if assignment.tenant_id != user_tenant_id:
            raise WarehousePermissionDenied("Assignment tenant mismatch.")

    @staticmethod
    def assert_capacity_capacity_sufficient(capacity, requested):
        if capacity is None:
            raise WarehousePermissionDenied("Capacity record is required.")
        if requested is None or requested < 0:
            raise WarehousePermissionDenied("Requested capacity must be non-negative.")
        if (capacity.capacity - capacity.used) < requested:
            raise WarehousePermissionDenied("Insufficient remaining capacity.")