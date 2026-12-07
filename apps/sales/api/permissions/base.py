# apps/sales/api/permissions/base.py

from apps.accounts.api.permissions.base import BaseAPIPermission
from apps.sales.access.actor import resolve_sales_actor

__all__ = ["SalesBasePermission", "IsSalesActor"]


class SalesBasePermission(BaseAPIPermission):
    required_policy = None
    message = "You do not have permission to perform this action."
    code = "sales_permission_denied"

    def resolve_sales_actor(self, request):
        return resolve_sales_actor(request)

    def has_permission(self, request, view):
        actor = self.resolve_sales_actor(request)
        if actor is None or not actor.is_authenticated or not actor.user_id:
            return self.deny(code="not_authenticated", message="Authentication required.")
        if not actor.tenant_id:
            return self.deny(code="tenant_context_missing", message="Tenant context is required.")
        if self.required_policy is None:
            return True
        permissions = getattr(actor, "permission_codes", frozenset())
        if self.required_policy in permissions:
            return True
        if getattr(actor, "is_tenant_admin", False) or getattr(actor, "is_platform_admin", False):
            return True
        return self.deny(code=self.code, message=self.message)

    def has_object_permission(self, request, view, obj):
        actor = self.resolve_sales_actor(request)
        if actor is None or not actor.tenant_id:
            return False
        obj_tenant = getattr(obj, "tenant_id", None)
        if obj_tenant is None or str(obj_tenant) != str(actor.tenant_id):
            return False
        return True


class IsSalesActor(SalesBasePermission):
    required_policy = None