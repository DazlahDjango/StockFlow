from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.accounts.access.platform import is_platform_superadmin
from apps.common.constants import TENANT_ADMIN_ROLES, UserRole


def _tenant(request):
    return getattr(request, "tenant", None)


def _membership(request):
    return getattr(request, "tenant_membership", None)


def _role(request):
    membership = _membership(request)
    return getattr(membership, "role", None) if membership is not None else None


class HasTenantContext(BasePermission):
    message = "Tenant context is required for this operation."

    def has_permission(self, request, view):
        if is_platform_superadmin(getattr(request, "user", None)):
            return _tenant(request) is not None
        return _tenant(request) is not None and _membership(request) is not None


class ReadOnly(BasePermission):
    message = "This operation is read-only."

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS


class IsTenantMember(HasTenantContext):
    message = "You must be an active member of this tenant."


class IsTenantAdmin(HasTenantContext):
    message = "Tenant administrator privileges are required."

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        if is_platform_superadmin(getattr(request, "user", None)):
            return True
        return _role(request) in TENANT_ADMIN_ROLES


class IsTenantOwner(HasTenantContext):
    message = "Tenant owner privileges are required."

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        if is_platform_superadmin(getattr(request, "user", None)):
            return True
        return _role(request) == UserRole.BUSINESS_OWNER