# apps/sales/querysets/customer_contact.py

from django.db.models import Q

from apps.sales.constants import ContactType
from apps.sales.querysets.base import SalesQuerySet


class CustomerContactQuerySet(SalesQuerySet):
    def with_customer(self):
        return self.select_related("customer")

    def with_full_detail(self):
        return self.with_tenant().with_customer().with_actor()

    def by_customer(self, customer):
        if customer is None:
            return self.none()
        return self.filter(customer=customer)

    def by_customer_id(self, customer_id):
        if not customer_id:
            return self.none()
        return self.filter(customer_id=customer_id)

    def by_contact_type(self, contact_type):
        if not contact_type:
            return self
        if isinstance(contact_type, (list, tuple, set)):
            return self.filter(contact_type__in=contact_type)
        return self.filter(contact_type=contact_type)

    def by_email(self, email):
        if not email:
            return self.none()
        return self.filter(email__iexact=email)

    def primary(self):
        return self.filter(contact_type=ContactType.PRIMARY)

    def billing(self):
        return self.filter(contact_type=ContactType.BILLING)

    def shipping(self):
        return self.filter(contact_type=ContactType.SHIPPING)

    def technical(self):
        return self.filter(contact_type=ContactType.TECHNICAL)

    def general(self):
        return self.filter(contact_type=ContactType.GENERAL)

    def emergency(self):
        return self.filter(contact_type=ContactType.EMERGENCY)

    def active(self):
        return self.filter(is_active=True)

    def inactive(self):
        return self.filter(is_active=False)

    def search(self, term):
        if not term:
            return self
        return self.filter(Q(first_name__icontains=term) | Q(last_name__icontains=term) | Q(email__icontains=term) | Q(phone__icontains=term) | Q(company__icontains=term))

    def for_update(self):
        return self.select_for_update()

    def ordered_by_type(self):
        return self.order_by("contact_type", "last_name", "first_name")