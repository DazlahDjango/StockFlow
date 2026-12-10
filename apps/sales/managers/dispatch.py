# apps/sales/managers/dispatch.py

from django.db import models
from .base import SoftDeleteSalesManager
from apps.sales.querysets.dispatch import DispatchQuerySet


class DispatchManager(SoftDeleteSalesManager.from_queryset(DispatchQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def active(self):
        return self.get_queryset().active()

    def terminal(self):
        return self.get_queryset().terminal()

    def by_order(self, order):
        return self.get_queryset().by_order(order)

    def by_fulfilment(self, fulfilment):
        return self.get_queryset().by_fulfilment(fulfilment)

    def by_number(self, number):
        return self.get_queryset().by_number(number)

    def by_tracking_number(self, tracking):
        return self.get_queryset().by_tracking_number(tracking)

    def in_transit(self):
        return self.get_queryset().in_transit()

    def awaiting_delivery_confirmation(self):
        return self.get_queryset().awaiting_delivery_confirmation()

    def lock_for_transition(self):
        return self.get_queryset().lock_for_transition()