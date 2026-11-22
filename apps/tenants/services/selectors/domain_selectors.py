from apps.tenants.models import TenantDomain


def list_domains(tenant):
    if tenant is None:
        return TenantDomain.objects.none()
    return TenantDomain.objects.for_tenant(tenant).order_by("-is_primary", "hostname")