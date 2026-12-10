# apps/sales/managers/return_order_line.py

from django.db import models
from .base import SoftDeleteSalesManager
from apps.sales.querysets.return_order_line import ReturnOrderLineQuerySet


class ReturnOrderLineManager(SoftDeleteSalesManager.from_queryset(ReturnOrderLineQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def by_return(self, return_order):
        return self.get_queryset().by_return(return_order)

    def by_return_id(self, return_id):
        return self.get_queryset().by_return_id(return_id)

    def by_order_line(self, order_line):
        return self.get_queryset().by_order_line(order_line)

    def requiring_disposition(self):
        return self.get_queryset().requiring_disposition()

    def restock(self):
        return self.get_queryset().restock()

    def quarantine(self):
        return self.get_queryset().quarantine()

    def scrap(self):
        return self.get_queryset().scrap()

    def for_update(self):
        return self.get_queryset().for_update()