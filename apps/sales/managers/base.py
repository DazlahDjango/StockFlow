# apps/sales/managers/base.py

from django.db import models

from apps.sales.querysets.base import SalesQuerySet


class SalesManager(models.Manager.from_queryset(SalesQuerySet)):
    pass


class SalesTenantManager(SalesManager):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def active(self):
        return self.get_queryset().active()

    def deleted(self):
        return self.get_queryset().deleted()


class SoftDeleteSalesManager(SalesTenantManager):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)