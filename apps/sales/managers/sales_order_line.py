# apps/sales/managers/sales_order_line.py

from django.db import models
from .base import SoftDeleteSalesManager
from apps.sales.querysets.sales_order_line import SalesOrderLineQuerySet


class SalesOrderLineManager(SoftDeleteSalesManager.from_queryset(SalesOrderLineQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def active(self):
        return self.get_queryset().active()

    def by_order(self, order):
        return self.get_queryset().by_order(order)

    def by_order_id(self, order_id):
        return self.get_queryset().by_order_id(order_id)

    def requiring_reservation(self):
        return self.get_queryset().requiring_reservation()

    def requiring_fulfilment(self):
        return self.get_queryset().requiring_fulfilment()

    def requiring_dispatch(self):
        return self.get_queryset().requiring_dispatch()

    def lock_for_transition(self):
        return self.get_queryset().lock_for_transition()