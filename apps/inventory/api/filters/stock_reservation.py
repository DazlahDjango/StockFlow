from django_filters import rest_framework as filters

from apps.inventory.constants import ReferenceType, ReservationStatus
from apps.inventory.models import StockReservation

__all__ = ["StockReservationFilter"]


class StockReservationFilter(filters.FilterSet):
    product = filters.UUIDFilter(field_name="product_id")
    warehouse = filters.UUIDFilter(field_name="warehouse_id")
    status = filters.ChoiceFilter(choices=ReservationStatus.choices)
    statuses = filters.MultipleChoiceFilter(field_name="status", choices=ReservationStatus.choices)
    reference_type = filters.ChoiceFilter(choices=ReferenceType.choices)
    reference_id = filters.CharFilter(field_name="reference_id", lookup_expr="exact")
    active_only = filters.BooleanFilter(method="filter_active_only")
    expired_only = filters.BooleanFilter(method="filter_expired_only")
    expiring_before = filters.IsoDateTimeFilter(method="filter_expiring_before")
    order = filters.OrderingFilter(fields=(("created_at", "created_at"), ("expires_at", "expires_at"), ("quantity", "quantity")))

    class Meta:
        model = StockReservation
        fields = ("product", "warehouse", "status", "statuses", "reference_type", "reference_id", "active_only", "expired_only", "expiring_before")

    def filter_active_only(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.active_reservations()

    def filter_expired_only(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.expired()

    def filter_expiring_before(self, queryset, name, value):
        if value is None:
            return queryset
        return queryset.expiring_before(value)