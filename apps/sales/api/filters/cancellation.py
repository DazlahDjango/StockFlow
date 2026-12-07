# apps/sales/api/filters/cancellation.py

import django_filters

from apps.sales.constants import CancellationReason, CancellationStatus
from apps.sales.models import Cancellation

__all__ = ["CancellationFilter"]


class CancellationFilter(django_filters.FilterSet):
    order_id = django_filters.UUIDFilter(field_name="order_id")
    status = django_filters.CharFilter(method="filter_status")
    reason = django_filters.CharFilter(method="filter_reason")
    requested_by = django_filters.UUIDFilter(field_name="requested_by_id")
    approved_by = django_filters.UUIDFilter(field_name="approved_by_id")
    reference = django_filters.CharFilter(field_name="reference", lookup_expr="iexact")
    search = django_filters.CharFilter(method="filter_search")
    pending = django_filters.BooleanFilter(method="filter_pending")
    resolved = django_filters.BooleanFilter(method="filter_resolved")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = Cancellation
        fields = ("order_id", "status", "reason", "requested_by", "approved_by")

    def filter_status(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in CancellationStatus.values for v in values):
            return queryset.none()
        return queryset.filter(status__in=values)

    def filter_reason(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in CancellationReason.values for v in values):
            return queryset.none()
        return queryset.filter(reason__in=values)

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.search(value)

    def filter_pending(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.pending()

    def filter_resolved(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.resolved()