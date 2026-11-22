from functools import wraps

from apps.common.exceptions import PermissionDeniedError


def _extract_role(actor, tenant):
    from apps.tenants.models import TenantMembership
    membership = TenantMembership.objects.resolve_for(actor, tenant)
    return membership.role if membership is not None else None


def require_role(*allowed_roles):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, actor=None, tenant=None, **kwargs):
            role = _extract_role(actor, tenant)
            if role not in allowed_roles:
                raise PermissionDeniedError(details={"role": role, "allowed": list(allowed_roles)})
            return func(*args, actor=actor, tenant=tenant, **kwargs)
        return wrapper
    return decorator


def require_tenant_admin(func):
    from apps.common.constants import TENANT_ADMIN_ROLES
    return require_role(*TENANT_ADMIN_ROLES)(func)


def require_tenant_owner(func):
    from apps.common.constants import UserRole
    return require_role(UserRole.BUSINESS_OWNER)(func)