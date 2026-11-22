from django.db import models

from apps.common.exceptions import TenantContextMissing


class TenantScopedQuerySet(models.QuerySet):
    def for_tenant(self, tenant):
        if tenant is None:
            raise TenantContextMissing()
        return self.filter(tenant=tenant)

    def for_tenant_id(self, tenant_id):
        if tenant_id is None:
            raise TenantContextMissing()
        return self.filter(tenant_id=tenant_id)