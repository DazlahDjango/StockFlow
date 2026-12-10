# apps/sales/managers/sales_order.py

from django.db import models
from .base import SoftDeleteSalesManager
from apps.sales.querysets.sales_order import SalesOrderQuerySet


class SalesOrderManager(SoftDeleteSalesManager.from_queryset(SalesOrderQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def active(self):
        return self.get_queryset().active()

    def draft(self):
        return self.get_queryset().draft()

    def open(self):
        return self.get_queryset().open()

    def closed(self):
        return self.get_queryset().closed()

    def pending_approval(self):
        return self.get_queryset().pending_approval()

    def on_hold(self):
        return self.get_queryset().on_hold()

    def overdue(self):
        return self.get_queryset().overdue()

    def by_number(self, number):
        return self.get_queryset().by_number(number)

    def by_customer(self, customer):
        return self.get_queryset().by_customer(customer)

    def by_status(self, status):
        return self.get_queryset().by_status(status)

    def lock_for_transition(self):
        return self.get_queryset().lock_for_transition()