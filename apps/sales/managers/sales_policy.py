# apps/sales/managers/sales_policy.py

from django.db import models

from apps.sales.querysets.sales_policy import SalesPolicyQuerySet


class SalesPolicyManager(models.Manager.from_queryset(SalesPolicyQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def by_key(self, key):
        return self.get_queryset().by_key(key)

    def by_keys(self, keys):
        return self.get_queryset().by_keys(keys)

    def enabled(self):
        return self.get_queryset().enabled()

    def required(self):
        return self.get_queryset().required()

    def overridable(self):
        return self.get_queryset().overridable()

    def lock_for_transition(self):
        return self.get_queryset().lock_for_transition()