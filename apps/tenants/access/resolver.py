from apps.common.exceptions import TenantContextMissing
from apps.tenants.exceptions import TenantInactive, TenantNotFound
from apps.tenants.models import Tenant, TenantMembership


def resolve_tenant(slug):
    if not slug:
        return None
    return Tenant.objects.get_by_slug(slug)


def resolve_tenant_or_fail(slug):
    if not slug:
        raise TenantContextMissing(details={"reason": "slug_missing"})
    tenant = resolve_tenant(slug)
    if tenant is None:
        raise TenantNotFound(details={"slug": slug})
    if not tenant.is_active:
        raise TenantInactive(details={"slug": slug, "status": getattr(tenant, "status", None)})
    return tenant


def resolve_membership(user, tenant):
    if user is None or tenant is None:
        return None
    if not getattr(user, "is_authenticated", False):
        return None
    return TenantMembership.objects.resolve_for(user, tenant)