from apps.warehouse.api.permissions.base import WarehouseScopedPermission
from apps.warehouse.exceptions import WarehouseScopeDenied

__all__ = ["HasWarehouseContext", "IsAssignedToTargetWarehouse"]


class HasWarehouseContext(WarehouseScopedPermission):
    code = "warehouse_context_missing"
    message = "Warehouse context is required for this operation."

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        warehouse = self.resolve_warehouse(request)
        if warehouse is None:
            return self.deny("warehouse_context_missing", "Warehouse context is required for this operation.")
        return True


class IsAssignedToTargetWarehouse(WarehouseScopedPermission):
    code = "warehouse_scope_denied"
    message = "You are not assigned to the target warehouse."

    def has_object_permission(self, request, view, obj):
        warehouse = getattr(obj, "warehouse", None) or obj
        if warehouse is None:
            return self.deny("warehouse_context_missing", "Object has no warehouse context.")
        scope = self.resolve_scope(request)
        if not scope:
            return True
        if warehouse.pk in scope:
            return True
        return self.deny("warehouse_scope_denied", "You are not assigned to the target warehouse.")