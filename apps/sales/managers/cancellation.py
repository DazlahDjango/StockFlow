# apps/sales/managers/cancellation.py

from django.db import models
from .base import SoftDeleteSalesManager
from apps.sales.querysets.cancellation import CancellationQuerySet


class CancellationManager(SoftDeleteSalesManager.from_queryset(CancellationQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def pending(self):
        return self.get_queryset().pending()

    def resolved(self):
        return self.get_queryset().resolved()

    def by_order(self, order):
        return self.get_queryset().by_order(order)

    def by_order_id(self, order_id):
        return self.get_queryset().by_order_id(order_id)

    def lock_for_transition(self):
        return self.get_queryset().lock_for_transition()