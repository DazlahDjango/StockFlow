# apps/sales/api/filters/customer.py

import django_filters

from apps.sales.constants import CustomerStatus, CustomerTier, CustomerType, PaymentTerms
from apps.sales.models import Customer

__all__ = ["CustomerFilter"]


class CustomerFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(method="filter_status")
    tier = django_filters.CharFilter(method="filter_tier")
    customer_type = django_filters.CharFilter(method="filter_customer_type")
    payment_terms = django_filters.CharFilter(method="filter_payment_terms")
    currency = django_filters.CharFilter(field_name="currency", lookup_expr="iexact")
    sales_rep = django_filters.UUIDFilter(field_name="sales_rep_id")
    parent_customer_id = django_filters.UUIDFilter(field_name="parent_customer_id")
    search = django_filters.CharFilter(method="filter_search")
    customer_number = django_filters.CharFilter(field_name="customer_number", lookup_expr="iexact")
    email = django_filters.CharFilter(field_name="email", lookup_expr="iexact")
    phone = django_filters.CharFilter(field_name="phone", lookup_expr="exact")
    min_credit_limit = django_filters.NumberFilter(field_name="credit_limit", lookup_expr="gte")
    max_credit_limit = django_filters.NumberFilter(field_name="credit_limit", lookup_expr="lte")
    min_credit_used = django_filters.NumberFilter(field_name="credit_used", lookup_expr="gte")
    max_credit_used = django_filters.NumberFilter(field_name="credit_used", lookup_expr="lte")
    blacklisted = django_filters.BooleanFilter(method="filter_blacklisted")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = Customer
        fields = ("status", "tier", "customer_type", "payment_terms", "currency", "sales_rep", "parent_customer_id")

    def filter_status(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in CustomerStatus.values for v in values):
            return queryset.none()
        return queryset.filter(status__in=values)

    def filter_tier(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in CustomerTier.values for v in values):
            return queryset.none()
        return queryset.filter(tier__in=values)

    def filter_customer_type(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in CustomerType.values for v in values):
            return queryset.none()
        return queryset.filter(customer_type__in=values)

    def filter_payment_terms(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in PaymentTerms.values for v in values):
            return queryset.none()
        return queryset.filter(payment_terms__in=values)

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.search(value)

    def filter_blacklisted(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.blacklisted()
        return queryset.exclude(status="blacklisted")