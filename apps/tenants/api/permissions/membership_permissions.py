from apps.accounts.access.platform import is_platform_superadmin
from apps.common.constants import TENANT_ADMIN_ROLES, UserRole

from .base import HasTenantContext, IsTenantAdmin


class CanInviteMember(IsTenantAdmin):
    pass


class CanManageMembership(IsTenantAdmin):
    pass


class CanRevokeInvitation(IsTenantAdmin):
    pass


class CanChangeRole(IsTenantAdmin):
    def has_object_permission(self, request, view, obj):
        if not super().has_permission(request, view):
            return False
        return _can_change_role(request, obj)


def _can_change_role(request, target_membership):
    if is_platform_superadmin(getattr(request, "user", None)):
        return True
    actor_role = getattr(getattr(request, "tenant_membership", None), "role", None)
    if actor_role is None:
        return False
    if target_membership is None:
        return actor_role in TENANT_ADMIN_ROLES
    if target_membership.role == UserRole.BUSINESS_OWNER and actor_role != UserRole.BUSINESS_OWNER:
        return False
    return actor_role in TENANT_ADMIN_ROLES