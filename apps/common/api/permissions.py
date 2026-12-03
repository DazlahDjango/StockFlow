from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.accounts.access.platform import is_platform_superadmin
from apps.common.constants import READ_ONLY_ROLES, TENANT_ADMIN_ROLES, TENANT_STAFF_ROLES


def _membership_of(request):
    return getattr(request, "tenant_membership", None)


def _role_of(request):
    membership = _membership_of(request)
    if membership is None:
        return None
    return getattr(membership, "role", None)


def _tenant_of(request):
    return getattr(request, "tenant", None)


class IsAuthenticatedAndTenantMember(BasePermission):
    message = "You must be an authenticated member of this tenant."

    def has_permission(self, request, view):
        user = getattr(request, "user", None)
        if user is None or not user.is_authenticated:
            return False
        if is_platform_superadmin(user):
            return _tenant_of(request) is not None
        if _tenant_of(request) is None:
            return False
        return _membership_of(request) is not None


class IsTenantStaff(BasePermission):
    message = "Staff-level access is required for this tenant."

    def has_permission(self, request, view):
        if not IsAuthenticatedAndTenantMember().has_permission(request, view):
            return False
        if is_platform_superadmin(getattr(request, "user", None)):
            return True
        return _role_of(request) in TENANT_STAFF_ROLES or _role_of(request) in TENANT_ADMIN_ROLES


class IsTenantAdmin(BasePermission):
    message = "Administrator-level access is required for this tenant."

    def has_permission(self, request, view):
        if not IsAuthenticatedAndTenantMember().has_permission(request, view):
            return False
        if is_platform_superadmin(getattr(request, "user", None)):
            return True
        return _role_of(request) in TENANT_ADMIN_ROLES


class ReadOnly(BasePermission):
    message = "Read-only access."

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS