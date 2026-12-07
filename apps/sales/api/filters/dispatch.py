# apps/sales/api/filters/dispatch.py

import django_filters

from apps.sales.constants import DispatchStatus
from apps.sales.models import Dispatch

__all__ = ["DispatchFilter"]


class DispatchFilter(django_filters.FilterSet):
    order_id = django_filters.UUIDFilter(field_name="order_id")
    fulfilment_id = django_filters.UUIDFilter(field_name="fulfilment_id")
    customer_id = django_filters.UUIDFilter(field_name="customer_id")
    warehouse_id = django_filters.UUIDFilter(field_name="warehouse_id")
    status = django_filters.CharFilter(method="filter_status")
    dispatch_number = django_filters.CharFilter(field_name="dispatch_number", lookup_expr="iexact")
    carrier = django_filters.CharFilter(field_name="carrier", lookup_expr="icontains")
    tracking_number = django_filters.CharFilter(field_name="tracking_number", lookup_expr="exact")
    search = django_filters.CharFilter(method="filter_search")
    dispatched_after = django_filters.IsoDateTimeFilter(field_name="dispatched_at", lookup_expr="gte")
    dispatched_before = django_filters.IsoDateTimeFilter(field_name="dispatched_at", lookup_expr="lte")
    expected_delivery_after = django_filters.IsoDateTimeFilter(field_name="expected_delivery_at", lookup_expr="gte")
    expected_delivery_before = django_filters.IsoDateTimeFilter(field_name="expected_delivery_at", lookup_expr="lte")
    delivered_after = django_filters.IsoDateTimeFilter(field_name="delivered_at", lookup_expr="gte")
    delivered_before = django_filters.IsoDateTimeFilter(field_name="delivered_at", lookup_expr="lte")
    active_only = django_filters.BooleanFilter(method="filter_active_only")
    in_transit = django_filters.BooleanFilter(method="filter_in_transit")

    class Meta:
        model = Dispatch
        fields = ("order_id", "fulfilment_id", "customer_id", "warehouse_id", "status", "carrier", "tracking_number")

    def filter_status(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in DispatchStatus.values for v in values):
            return queryset.none()
        return queryset.filter(status__in=values)

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.search(value)

    def filter_active_only(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.active()

    def filter_in_transit(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.in_transit()