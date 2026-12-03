from apps.accounts.access.platform import is_platform_superadmin
from apps.common.constants import TENANT_ADMIN_ROLES
from apps.common.exceptions import PermissionDeniedError, TenantContextMissing
from apps.tenants.models import TenantMembership


class CrossTenantWriteForbidden(PermissionDeniedError):
    code = "cross_tenant_write_forbidden"
    default_message = "Cross-tenant writes are not permitted."


def _tenant_id_of(obj):
    if obj is None:
        return None
    tenant = getattr(obj, "tenant", None)
    if tenant is not None:
        return getattr(tenant, "pk", tenant)
    return getattr(obj, "tenant_id", None)


def _tenant_id_of_context(tenant):
    if tenant is None:
        return None
    return getattr(tenant, "pk", tenant)


def is_same_tenant(obj, tenant):
    obj_tenant_id = _tenant_id_of(obj)
    ctx_tenant_id = _tenant_id_of_context(tenant)
    if obj_tenant_id is None or ctx_tenant_id is None:
        return False
    return obj_tenant_id == ctx_tenant_id


def assert_same_tenant(obj, tenant):
    if tenant is None:
        raise TenantContextMissing()
    if not is_same_tenant(obj, tenant):
        raise CrossTenantWriteForbidden(details={"object_tenant": _tenant_id_of(obj), "context_tenant": _tenant_id_of_context(tenant)})


def assert_tenant_access(user, tenant):
    if tenant is None:
        raise TenantContextMissing()
    if is_platform_superadmin(user):
        return None
    membership = TenantMembership.objects.resolve_for(user, tenant)
    if membership is None:
        raise PermissionDeniedError(details={"reason": "not_a_member"})
    return membership


def assert_tenant_member(user, tenant):
    return assert_tenant_access(user, tenant)


def assert_tenant_admin(user, tenant):
    if is_platform_superadmin(user):
        if tenant is None:
            raise TenantContextMissing()
        return None
    membership = assert_tenant_access(user, tenant)
    if membership.role not in TENANT_ADMIN_ROLES:
        raise PermissionDeniedError(details={"reason": "not_admin", "role": membership.role})
    return membership

def assert_tenant_owner(user, tenant):
    from apps.common.constants import UserRole
    if is_platform_superadmin(user):
        if tenant is None:
            raise TenantContextMissing()
        return None
    membership = assert_tenant_access(user, tenant)
    if membership.role != UserRole.BUSINESS_OWNER:
        raise PermissionDeniedError(details={"reason": "not_owner", "role": membership.role})
    return membership