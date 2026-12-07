# apps/suppliers/managers/supplier_quota.py

from apps.suppliers.constants import SUPPLIER_DEFAULT_QUOTAS, SupplierQuotaKey
from apps.suppliers.managers.base import SupplierManager
from apps.suppliers.querysets.supplier_quota import SupplierQuotaQuerySet


class SupplierQuotaManager(SupplierManager.from_queryset(SupplierQuotaQuerySet)):
    def get_queryset(self):
        return super().get_queryset()

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def get_limit(self, tenant, key):
        quota = self.get_queryset().for_tenant(tenant).active().for_key(key).first()
        if quota is not None:
            return quota.limit
        return SUPPLIER_DEFAULT_QUOTAS.get(key)

    def get_used(self, tenant, key):
        quota = self.get_queryset().for_tenant(tenant).active().for_key(key).first()
        if quota is not None:
            return quota.used
        return 0

    def has_capacity(self, tenant, key, increment=1):
        limit = self.get_limit(tenant, key)
        if limit is None:
            return True
        used = self.get_used(tenant, key)
        return (used + increment) <= limit

    def increment_usage(self, tenant, key, amount=1):
        quota = self.get_queryset().for_tenant(tenant).for_key(key).first()
        if quota is None:
            limit = SUPPLIER_DEFAULT_QUOTAS.get(key)
            return self.create(tenant=tenant, key=key, limit=limit, used=amount)
        quota.used = quota.used + amount
        quota.save(update_fields=["used", "updated_at"])
        return quota

    def decrement_usage(self, tenant, key, amount=1):
        quota = self.get_queryset().for_tenant(tenant).for_key(key).first()
        if quota is None:
            return None
        quota.used = max(quota.used - amount, 0)
        quota.save(update_fields=["used", "updated_at"])
        return quota

    def set_limit(self, tenant, key, limit, *, actor=None):
        quota = self.get_queryset().for_tenant(tenant).for_key(key).first()
        if quota is not None:
            quota.limit = limit
            quota.updated_by = actor
            quota.save(update_fields=["limit", "updated_by", "updated_at"])
            return quota
        return self.create(tenant=tenant, key=key, limit=limit, used=0, created_by=actor, updated_by=actor)

    def ensure_defaults(self, tenant, *, actor=None):
        created = []
        for key, limit in SUPPLIER_DEFAULT_QUOTAS.items():
            exists = self.get_queryset().for_tenant(tenant).for_key(key).exists()
            if exists:
                continue
            created.append(self.create(tenant=tenant, key=key, limit=limit, used=0, created_by=actor, updated_by=actor))
        return created

    def exceeded_quotas(self, tenant):
        return self.get_queryset().for_tenant(tenant).active().exceeded()