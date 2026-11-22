from apps.common.exceptions import TenantContextMissing
from apps.tenants.access.registry import TenantScopedRegistry


def scoped_for_tenant(model, tenant):
    if tenant is None:
        raise TenantContextMissing()
    entry = TenantScopedRegistry.get(model)
    field = entry["field"] if entry is not None else "tenant"
    return model._default_manager.filter(**{field: tenant})


def scoped_queryset_for(model, tenant, queryset=None):
    if tenant is None:
        raise TenantContextMissing()
    entry = TenantScopedRegistry.get(model)
    field = entry["field"] if entry is not None else "tenant"
    base = queryset if queryset is not None else model._default_manager.all()
    return base.filter(**{field: tenant})