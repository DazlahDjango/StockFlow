from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.api.permissions.base import WarehouseScopedPermission

__all__ = ["CanManageSettings", "CanViewSettings"]


class _SettingsPolicyPermission(WarehouseScopedPermission):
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


class CanViewSettings(_SettingsPolicyPermission):
    policy_code = "warehouse.settings.view"
    code = "settings_view_denied"
    message = "You do not have permission to view warehouse settings."


class CanManageSettings(_SettingsPolicyPermission):
    policy_code = "warehouse.settings.manage"
    code = "settings_manage_denied"
    message = "You do not have permission to manage warehouse settings."