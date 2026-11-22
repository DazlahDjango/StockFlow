from django.db import models


class QuotaQuerySet(models.QuerySet):
    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant)

    def for_tenant_id(self, tenant_id):
        if tenant_id is None:
            return self.none()
        return self.filter(tenant_id=tenant_id)

    def for_key(self, key):
        if not key:
            return self.none()
        return self.filter(key=key)

    def for_tenant_key(self, tenant, key):
        return self.for_tenant(tenant).for_key(key)

    def all_quotas(self):
        return self