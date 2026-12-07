# apps/sales/querysets/customer.py

from django.db.models import Count, Q, Sum
from django.utils import timezone

from apps.sales.constants import CustomerStatus, CustomerTier, CustomerType
from apps.sales.querysets.base import SalesQuerySet


class CustomerQuerySet(SalesQuerySet):
    def with_contacts(self):
        return self.prefetch_related("contacts")

    def with_addresses(self):
        return self.prefetch_related("addresses")

    def with_full_detail(self):
        return self.with_tenant().with_contacts().with_addresses().with_actor()

    def by_number(self, number):
        if not number:
            return self.none()
        return self.filter(customer_number=number)

    def by_external_reference(self, reference):
        if not reference:
            return self.none()
        return self.filter(external_reference=reference)

    def by_email(self, email):
        if not email:
            return self.none()
        return self.filter(email__iexact=email)

    def by_phone(self, phone):
        if not phone:
            return self.none()
        return self.filter(phone=phone)

    def by_status(self, status):
        if not status:
            return self
        if isinstance(status, (list, tuple, set)):
            return self.filter(status__in=status)
        return self.filter(status=status)

    def by_type(self, customer_type):
        if not customer_type:
            return self
        return self.filter(customer_type=customer_type)

    def by_tier(self, tier):
        if not tier:
            return self
        return self.filter(tier=tier)

    def active(self):
        return self.filter(status=CustomerStatus.ACTIVE)

    def inactive(self):
        return self.filter(status=CustomerStatus.INACTIVE)

    def suspended(self):
        return self.filter(status=CustomerStatus.SUSPENDED)

    def blacklisted(self):
        return self.filter(status=CustomerStatus.BLACKLISTED)

    def prospect(self):
        return self.filter(status=CustomerStatus.PROSPECT)

    def individuals(self):
        return self.filter(customer_type=CustomerType.INDIVIDUAL)

    def businesses(self):
        return self.filter(customer_type=CustomerType.BUSINESS)

    def by_tier_gold_plus(self):
        return self.filter(tier__in=[CustomerTier.GOLD, CustomerTier.PLATINUM, CustomerTier.VIP])

    def search(self, term):
        if not term:
            return self
        return self.filter(Q(customer_number__icontains=term) | Q(name__icontains=term) | Q(email__icontains=term) | Q(phone__icontains=term) | Q(company_name__icontains=term))

    def created_since(self, moment):
        if moment is None:
            return self.none()
        return self.filter(created_at__gte=moment)

    def with_order_count(self):
        return self.annotate(order_count=Count("orders", distinct=True))

    def with_order_totals(self):
        return self.annotate(order_count=Count("orders", distinct=True), total_order_value=Sum("orders__total_amount"))

    def with_last_order_at(self):
        from django.db.models import Max
        return self.annotate(last_order_at=Max("orders__created_at"))

    def with_credit_outstanding(self):
        return self.annotate(outstanding_credit=Sum("orders__balance_due"))

    def for_update(self):
        return self.select_for_update()

    def lock_for_transition(self):
        return self.select_for_update().filter(is_deleted=False)

    def ordered_by_name(self):
        return self.order_by("name")

    def newest_first(self):
        return self.order_by("-created_at")