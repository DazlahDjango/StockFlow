# apps/suppliers/managers/base.py

from django.db import models

from apps.suppliers.querysets.base import SupplierScopedQuerySet


class SupplierManager(models.Manager.from_queryset(SupplierScopedQuerySet)):
    def get_queryset(self):
        return super().get_queryset()

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def active(self):
        return self.get_queryset().active()

    def deleted(self):
        return self.get_queryset().deleted()

    def for_tenant_active(self, tenant):
        return self.get_queryset().for_tenant(tenant).active()

    def get_or_none(self, **kwargs):
        try:
            return self.get(**kwargs)
        except self.model.DoesNotExist:
            return None