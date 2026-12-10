# apps/sales/managers/customer.py

from django.db import models
from .base import SoftDeleteSalesManager
from apps.sales.querysets.customer import CustomerQuerySet


class CustomerManager(SoftDeleteSalesManager.from_queryset(CustomerQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def active(self):
        return self.get_queryset().active()

    def blacklisted(self):
        return self.get_queryset().blacklisted()

    def by_number(self, number):
        return self.get_queryset().by_number(number)

    def by_email(self, email):
        return self.get_queryset().by_email(email)

    def by_status(self, status):
        return self.get_queryset().by_status(status)

    def by_tier(self, tier):
        return self.get_queryset().by_tier(tier)

    def search(self, term):
        return self.get_queryset().search(term)

    def with_order_totals(self):
        return self.get_queryset().with_order_totals()

    def lock_for_transition(self):
        return self.get_queryset().lock_for_transition()