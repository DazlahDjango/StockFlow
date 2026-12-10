# apps/sales/managers/return_order.py

from django.db import models
from .base import SoftDeleteSalesManager
from apps.sales.querysets.return_order import ReturnOrderQuerySet


class ReturnOrderManager(SoftDeleteSalesManager.from_queryset(ReturnOrderQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def open(self):
        return self.get_queryset().open()

    def terminal(self):
        return self.get_queryset().terminal()

    def by_number(self, number):
        return self.get_queryset().by_number(number)

    def by_order(self, order):
        return self.get_queryset().by_order(order)

    def by_customer(self, customer):
        return self.get_queryset().by_customer(customer)

    def by_warehouse(self, warehouse):
        return self.get_queryset().by_warehouse(warehouse)

    def requiring_approval(self):
        return self.get_queryset().requiring_approval()

    def requiring_receipt(self):
        return self.get_queryset().requiring_receipt()

    def requiring_inspection(self):
        return self.get_queryset().requiring_inspection()

    def lock_for_transition(self):
        return self.get_queryset().lock_for_transition()