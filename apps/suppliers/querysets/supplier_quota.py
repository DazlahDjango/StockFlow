# apps/suppliers/querysets/supplier_quota.py

from apps.suppliers.querysets.base import SupplierScopedQuerySet


class SupplierQuotaQuerySet(SupplierScopedQuerySet):
    def for_key(self, key):
        if not key:
            return self.none()
        return self.filter(key=key)

    def for_keys(self, keys):
        if not keys:
            return self.none()
        return self.filter(key__in=list(keys))

    def exceeded(self):
        from django.db.models import F
        return self.filter(used__gte=F("limit"))

    def with_relations(self):
        return self.with_tenant().with_creator().with_deleter()

    def ordered(self):
        return self.order_by("key")