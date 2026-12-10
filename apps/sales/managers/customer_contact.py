# apps/sales/managers/customer_contact.py

from django.db import models
from .base import SoftDeleteSalesManager
from apps.sales.querysets.customer_contact import CustomerContactQuerySet


class CustomerContactManager(SoftDeleteSalesManager.from_queryset(CustomerContactQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def by_customer(self, customer):
        return self.get_queryset().by_customer(customer)

    def by_customer_id(self, customer_id):
        return self.get_queryset().by_customer_id(customer_id)

    def by_contact_type(self, contact_type):
        return self.get_queryset().by_contact_type(contact_type)

    def primary(self):
        return self.get_queryset().primary()

    def active(self):
        return self.get_queryset().active()

    def search(self, term):
        return self.get_queryset().search(term)

    def for_update(self):
        return self.get_queryset().for_update()