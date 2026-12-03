from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.api.permissions.base import WarehouseScopedPermission

__all__ = ["CanManageCapacity", "CanViewCapacity"]


class _CapacityPolicyPermission(WarehouseScopedPermission):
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


class CanViewCapacity(_CapacityPolicyPermission):
    policy_code = "warehouse.capacity.view"
    code = "capacity_view_denied"
    message = "You do not have permission to view capacity."


class CanManageCapacity(_CapacityPolicyPermission):
    policy_code = "warehouse.capacity.manage"
    code = "capacity_manage_denied"
    message = "You do not have permission to manage capacity."