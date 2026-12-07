# apps/sales/api/filters/reservation.py

import django_filters

from apps.sales.constants import ReservationStatus
from apps.sales.models import Reservation

__all__ = ["ReservationFilter"]


class ReservationFilter(django_filters.FilterSet):
    order_id = django_filters.UUIDFilter(field_name="order_id")
    line_id = django_filters.UUIDFilter(field_name="line_id")
    product_id = django_filters.UUIDFilter(field_name="product_id")
    product_variant_id = django_filters.UUIDFilter(field_name="product_variant_id")
    warehouse_id = django_filters.UUIDFilter(field_name="warehouse_id")
    status = django_filters.CharFilter(method="filter_status")
    reference = django_filters.CharFilter(field_name="reference", lookup_expr="iexact")
    active_only = django_filters.BooleanFilter(method="filter_active_only")
    expiring_after = django_filters.IsoDateTimeFilter(field_name="expires_at", lookup_expr="gte")
    expiring_before = django_filters.IsoDateTimeFilter(field_name="expires_at", lookup_expr="lte")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = Reservation
        fields = ("order_id", "line_id", "product_id", "warehouse_id", "status")

    def filter_status(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in ReservationStatus.values for v in values):
            return queryset.none()
        return queryset.filter(status__in=values)

    def filter_active_only(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.active()