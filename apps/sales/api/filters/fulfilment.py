# apps/sales/api/filters/fulfilment.py

import django_filters

from apps.sales.constants import FulfilmentStatus
from apps.sales.models import Fulfilment

__all__ = ["FulfilmentFilter"]


class FulfilmentFilter(django_filters.FilterSet):
    order_id = django_filters.UUIDFilter(field_name="order_id")
    warehouse_id = django_filters.UUIDFilter(field_name="warehouse_id")
    dispatch_id = django_filters.UUIDFilter(field_name="dispatch_id")
    assigned_to = django_filters.UUIDFilter(field_name="assigned_to_id")
    status = django_filters.CharFilter(method="filter_status")
    fulfilment_number = django_filters.CharFilter(field_name="fulfilment_number", lookup_expr="iexact")
    search = django_filters.CharFilter(method="filter_search")
    active_only = django_filters.BooleanFilter(method="filter_active_only")
    requiring_pick = django_filters.BooleanFilter(method="filter_requiring_pick")
    requiring_pack = django_filters.BooleanFilter(method="filter_requiring_pack")
    requiring_dispatch = django_filters.BooleanFilter(method="filter_requiring_dispatch")
    started_after = django_filters.IsoDateTimeFilter(field_name="started_at", lookup_expr="gte")
    started_before = django_filters.IsoDateTimeFilter(field_name="started_at", lookup_expr="lte")
    dispatched_after = django_filters.IsoDateTimeFilter(field_name="dispatched_at", lookup_expr="gte")
    dispatched_before = django_filters.IsoDateTimeFilter(field_name="dispatched_at", lookup_expr="lte")

    class Meta:
        model = Fulfilment
        fields = ("order_id", "warehouse_id", "dispatch_id", "status", "assigned_to")

    def filter_status(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in FulfilmentStatus.values for v in values):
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

    def filter_requiring_pick(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.requiring_pick()

    def filter_requiring_pack(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.requiring_pack()

    def filter_requiring_dispatch(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.requiring_dispatch()