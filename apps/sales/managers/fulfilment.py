# apps/sales/managers/fulfilment.py

from django.db import models
from .base import SoftDeleteSalesManager
from apps.sales.querysets.fulfilment import FulfilmentQuerySet


class FulfilmentManager(SoftDeleteSalesManager.from_queryset(FulfilmentQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def active(self):
        return self.get_queryset().active()

    def terminal(self):
        return self.get_queryset().terminal()

    def by_order(self, order):
        return self.get_queryset().by_order(order)

    def by_warehouse(self, warehouse):
        return self.get_queryset().by_warehouse(warehouse)

    def requiring_pick(self):
        return self.get_queryset().requiring_pick()

    def requiring_pack(self):
        return self.get_queryset().requiring_pack()

    def requiring_dispatch(self):
        return self.get_queryset().requiring_dispatch()

    def lock_for_transition(self):
        return self.get_queryset().lock_for_transition()