# apps/sales/api/filters/return_order.py

import django_filters

from apps.sales.constants import ReturnReason, ReturnStatus
from apps.sales.models import ReturnOrder

__all__ = ["ReturnOrderFilter"]


class ReturnOrderFilter(django_filters.FilterSet):
    order_id = django_filters.UUIDFilter(field_name="order_id")
    dispatch_id = django_filters.UUIDFilter(field_name="dispatch_id")
    customer_id = django_filters.UUIDFilter(field_name="customer_id")
    warehouse_id = django_filters.UUIDFilter(field_name="warehouse_id")
    status = django_filters.CharFilter(method="filter_status")
    reason = django_filters.CharFilter(method="filter_reason")
    return_number = django_filters.CharFilter(field_name="return_number", lookup_expr="iexact")
    requested_by = django_filters.UUIDFilter(field_name="requested_by_id")
    approved_by = django_filters.UUIDFilter(field_name="approved_by_id")
    search = django_filters.CharFilter(method="filter_search")
    open = django_filters.BooleanFilter(method="filter_open")
    requiring_approval = django_filters.BooleanFilter(method="filter_requiring_approval")
    requiring_receipt = django_filters.BooleanFilter(method="filter_requiring_receipt")
    requiring_inspection = django_filters.BooleanFilter(method="filter_requiring_inspection")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    min_refund = django_filters.NumberFilter(field_name="refund_amount", lookup_expr="gte")
    max_refund = django_filters.NumberFilter(field_name="refund_amount", lookup_expr="lte")
    currency = django_filters.CharFilter(field_name="currency", lookup_expr="iexact")

    class Meta:
        model = ReturnOrder
        fields = ("order_id", "dispatch_id", "customer_id", "warehouse_id", "status", "reason", "requested_by", "approved_by", "currency")

    def filter_status(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in ReturnStatus.values for v in values):
            return queryset.none()
        return queryset.filter(status__in=values)

    def filter_reason(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in ReturnReason.values for v in values):
            return queryset.none()
        return queryset.filter(reason__in=values)

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.search(value)

    def filter_open(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.open()

    def filter_requiring_approval(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.requiring_approval()

    def filter_requiring_receipt(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.requiring_receipt()

    def filter_requiring_inspection(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.requiring_inspection()