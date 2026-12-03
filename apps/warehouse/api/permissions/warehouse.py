from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.api.permissions.base import WarehouseScopedPermission, WarehouseTenantPermission

__all__ = [
    "CanActivateWarehouse",
    "CanArchiveWarehouse",
    "CanCreateWarehouse",
    "CanDeleteWarehouse",
    "CanSetDefaultWarehouse",
    "CanSuspendWarehouse",
    "CanUpdateWarehouse",
    "CanViewWarehouse",
]


class _WarehousePolicyPermission(WarehouseTenantPermission):
    policy_code = None

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        actor = self.resolve_actor(request)
        try:
            WarehouseAssertions.assert_policy(actor, self.policy_code)
        except Exception as exc:
            return self.deny(getattr(exc, "code", "permission_denied"), getattr(exc, "message", None))
        return True


class CanViewWarehouse(_WarehousePolicyPermission):
    policy_code = "warehouse.warehouse.view"
    code = "warehouse_view_denied"
    message = "You do not have permission to view warehouses."


class CanCreateWarehouse(_WarehousePolicyPermission):
    policy_code = "warehouse.warehouse.create"
    code = "warehouse_create_denied"
    message = "You do not have permission to create warehouses."


class CanUpdateWarehouse(_WarehousePolicyPermission):
    policy_code = "warehouse.warehouse.update"
    code = "warehouse_update_denied"
    message = "You do not have permission to update warehouses."


class CanActivateWarehouse(_WarehousePolicyPermission):
    policy_code = "warehouse.warehouse.activate"
    code = "warehouse_activate_denied"
    message = "You do not have permission to activate warehouses."


class CanSuspendWarehouse(_WarehousePolicyPermission):
    policy_code = "warehouse.warehouse.suspend"
    code = "warehouse_suspend_denied"
    message = "You do not have permission to suspend warehouses."


class CanArchiveWarehouse(_WarehousePolicyPermission):
    policy_code = "warehouse.warehouse.archive"
    code = "warehouse_archive_denied"
    message = "You do not have permission to archive warehouses."


class CanDeleteWarehouse(_WarehousePolicyPermission):
    policy_code = "warehouse.warehouse.delete"
    code = "warehouse_delete_denied"
    message = "You do not have permission to delete warehouses."


class CanSetDefaultWarehouse(_WarehousePolicyPermission):
    policy_code = "warehouse.warehouse.set_default"
    code = "warehouse_set_default_denied"
    message = "You do not have permission to set the default warehouse."