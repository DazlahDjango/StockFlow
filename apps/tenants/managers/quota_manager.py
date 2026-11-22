from django.db import models

from apps.tenants.querysets import QuotaQuerySet


class QuotaManager(models.Manager.from_queryset(QuotaQuerySet)):
    use_in_migrations = True

    def for_tenant_key(self, tenant, key):
        return self.for_tenant(tenant).for_key(key).first()

    def lock_for_tenant_key(self, tenant, key):
        if tenant is None or not key:
            return None
        return self.select_for_update().filter(tenant=tenant, key=key).first()