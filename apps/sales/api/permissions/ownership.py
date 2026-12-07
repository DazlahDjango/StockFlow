# apps/sales/api/permissions/ownership.py

from apps.sales.api.permissions.base import SalesBasePermission

__all__ = ["IsOwnerOrAdmin"]


class IsOwnerOrAdmin(SalesBasePermission):
    def has_object_permission(self, request, view, obj):
        if not super().has_object_permission(request, view, obj):
            return False
        actor = self.resolve_sales_actor(request)
        if actor is None:
            return False
        if getattr(actor, "is_tenant_admin", False) or getattr(actor, "is_platform_admin", False):
            return True
        owner_id = getattr(obj, "created_by_id", None) or getattr(obj, "sales_rep_id", None) or getattr(obj, "assigned_to_id", None)
        if owner_id is None:
            return True
        return str(owner_id) == str(actor.user_id)