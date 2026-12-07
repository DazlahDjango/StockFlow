# apps/sales/api/permissions/tenant.py

from apps.sales.api.permissions.base import SalesBasePermission

__all__ = ["IsTenantMatch"]


class IsTenantMatch(SalesBasePermission):
    def has_object_permission(self, request, view, obj):
        if not super().has_object_permission(request, view, obj):
            return False
        actor = self.resolve_sales_actor(request)
        if actor is None:
            return False
        obj_tenant = getattr(obj, "tenant_id", None)
        return obj_tenant is not None and str(obj_tenant) == str(actor.tenant_id)