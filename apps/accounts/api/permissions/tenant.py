from apps.accounts.access.platform import is_platform_superadmin
from apps.accounts.api.permissions.base import BaseAPIPermission


class HasTenantContext(BaseAPIPermission):
    code = "tenant_context_missing"
    message = "Tenant context is required for this endpoint."

    def has_permission(self, request, view):
        if is_platform_superadmin(getattr(request, "user", None)):
            return True
        return getattr(request, "tenant", None) is not None


class IsMemberOfCurrentTenant(BaseAPIPermission):
    code = "tenant_access_denied"
    message = "You do not have an active membership in this tenant."

    def has_permission(self, request, view):
        if is_platform_superadmin(getattr(request, "user", None)):
            return getattr(request, "tenant", None) is not None
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            return False
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return False
        return str(actor.tenant_id) == str(tenant.id)