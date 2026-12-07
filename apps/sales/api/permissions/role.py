# apps/sales/api/permissions/role.py

from apps.sales.api.permissions.base import SalesBasePermission

__all__ = ["HasSalesRole"]


class HasSalesRole(SalesBasePermission):
    allowed_roles = frozenset()

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        actor = self.resolve_sales_actor(request)
        if actor is None:
            return False
        if getattr(actor, "is_tenant_admin", False) or getattr(actor, "is_platform_admin", False):
            return True
        if not self.allowed_roles:
            return True
        roles = getattr(actor, "role_codes", frozenset())
        if not (roles & self.allowed_roles):
            return self.deny(code="role_required", message="Required role is missing.")
        return True