# apps/sales/api/filters/sales_order.py

import django_filters

from apps.sales.constants import (
    ApprovalStatus,
    PaymentTerms,
    SalesOrderPriority,
    SalesOrderSource,
    SalesOrderStatus,
    ShippingMethod,
    TaxMode,
)
from apps.sales.models import SalesOrder

__all__ = ["SalesOrderFilter"]


class SalesOrderFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(method="filter_status")
    priority = django_filters.CharFilter(method="filter_priority")
    source = django_filters.CharFilter(method="filter_source")
    approval_status = django_filters.CharFilter(method="filter_approval_status")
    payment_terms = django_filters.CharFilter(method="filter_payment_terms")
    shipping_method = django_filters.CharFilter(method="filter_shipping_method")
    tax_mode = django_filters.CharFilter(method="filter_tax_mode")
    customer_id = django_filters.UUIDFilter(field_name="customer_id")
    warehouse_id = django_filters.UUIDFilter(field_name="warehouse_id")
    assigned_to = django_filters.UUIDFilter(field_name="assigned_to_id")
    created_by = django_filters.UUIDFilter(field_name="created_by_id")
    currency = django_filters.CharFilter(field_name="currency", lookup_expr="iexact")
    min_total = django_filters.NumberFilter(field_name="total_amount", lookup_expr="gte")
    max_total = django_filters.NumberFilter(field_name="total_amount", lookup_expr="lte")
    min_balance = django_filters.NumberFilter(field_name="balance_due", lookup_expr="gte")
    max_balance = django_filters.NumberFilter(field_name="balance_due", lookup_expr="lte")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    expected_dispatch_after = django_filters.IsoDateTimeFilter(field_name="expected_dispatch_at", lookup_expr="gte")
    expected_dispatch_before = django_filters.IsoDateTimeFilter(field_name="expected_dispatch_at", lookup_expr="lte")
    expires_after = django_filters.IsoDateTimeFilter(field_name="expires_at", lookup_expr="gte")
    expires_before = django_filters.IsoDateTimeFilter(field_name="expires_at", lookup_expr="lte")
    overdue = django_filters.BooleanFilter(method="filter_overdue")
    open = django_filters.BooleanFilter(method="filter_open")
    closed = django_filters.BooleanFilter(method="filter_closed")
    pending_approval = django_filters.BooleanFilter(method="filter_pending_approval")
    on_hold = django_filters.BooleanFilter(method="filter_on_hold")
    search = django_filters.CharFilter(method="filter_search")
    external_reference = django_filters.CharFilter(field_name="external_reference", lookup_expr="iexact")
    tags = django_filters.CharFilter(method="filter_tags")

    class Meta:
        model = SalesOrder
        fields = ("status", "priority", "source", "customer_id", "warehouse_id", "currency", "payment_terms", "shipping_method", "tax_mode", "approval_status", "assigned_to")

    def _split(self, value):
        return [v.strip() for v in (value or "").split(",") if v.strip()]

    def filter_status(self, queryset, name, value):
        values = self._split(value)
        if not values:
            return queryset
        if any(v not in SalesOrderStatus.values for v in values):
            return queryset.none()
        return queryset.filter(status__in=values)

    def filter_priority(self, queryset, name, value):
        values = self._split(value)
        if not values:
            return queryset
        if any(v not in SalesOrderPriority.values for v in values):
            return queryset.none()
        return queryset.filter(priority__in=values)

    def filter_source(self, queryset, name, value):
        values = self._split(value)
        if not values:
            return queryset
        if any(v not in SalesOrderSource.values for v in values):
            return queryset.none()
        return queryset.filter(source__in=values)

    def filter_approval_status(self, queryset, name, value):
        values = self._split(value)
        if not values:
            return queryset
        if any(v not in ApprovalStatus.values for v in values):
            return queryset.none()
        return queryset.filter(approval_status__in=values)

    def filter_payment_terms(self, queryset, name, value):
        values = self._split(value)
        if not values:
            return queryset
        if any(v not in PaymentTerms.values for v in values):
            return queryset.none()
        return queryset.filter(payment_terms__in=values)

    def filter_shipping_method(self, queryset, name, value):
        values = self._split(value)
        if not values:
            return queryset
        if any(v not in ShippingMethod.values for v in values):
            return queryset.none()
        return queryset.filter(shipping_method__in=values)

    def filter_tax_mode(self, queryset, name, value):
        values = self._split(value)
        if not values:
            return queryset
        if any(v not in TaxMode.values for v in values):
            return queryset.none()
        return queryset.filter(tax_mode__in=values)

    def filter_overdue(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.overdue()

    def filter_open(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.open()

    def filter_closed(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.closed()

    def filter_pending_approval(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.pending_approval()

    def filter_on_hold(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.on_hold()

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.search(value)

    def filter_tags(self, queryset, name, value):
        values = self._split(value)
        if not values:
            return queryset
        return queryset.filter(tags__overlap=values)