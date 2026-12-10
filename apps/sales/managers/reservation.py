# apps/sales/managers/reservation.py

from django.db import models
from .base import SoftDeleteSalesManager
from apps.sales.querysets.reservation import ReservationQuerySet


class ReservationManager(SoftDeleteSalesManager.from_queryset(ReservationQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def active(self):
        return self.get_queryset().active()

    def terminal(self):
        return self.get_queryset().terminal()

    def by_order(self, order):
        return self.get_queryset().by_order(order)

    def by_line(self, line):
        return self.get_queryset().by_line(line)

    def by_product(self, product):
        return self.get_queryset().by_product(product)

    def expiring_before(self, moment):
        return self.get_queryset().expiring_before(moment)

    def expired_by_ttl(self):
        return self.get_queryset().expired_by_ttl()

    def lock_for_transition(self):
        return self.get_queryset().lock_for_transition()