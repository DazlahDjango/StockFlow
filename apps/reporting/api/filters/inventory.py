# apps/reporting/api/filters/inventory.py
import django_filters
from django.db.models import Q

__all__ = ["StockBalanceFilter", "StockMovementFilter", "StockReservationFilter", "StockTransferFilter", "StockAdjustmentFilter", "StockCountFilter", "StockReasonFilter", "MovementReferenceFilter"]


class StockBalanceFilter(django_filters.FilterSet):
    product_id = django_filters.NumberFilter(field_name="product_id")
    warehouse_id = django_filters.NumberFilter(field_name="warehouse_id")
    has_stock = django_filters.BooleanFilter(method="filter_has_stock")
    below_threshold = django_filters.NumberFilter(method="filter_below_threshold")

    def filter_has_stock(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.filter(quantity_on_hand__gt=0)
        return queryset.filter(quantity_on_hand=0)

    def filter_below_threshold(self, queryset, name, value):
        if value is None:
            return queryset
        return queryset.filter(quantity_on_hand__lte=value)


class StockMovementFilter(django_filters.FilterSet):
    product_id = django_filters.NumberFilter(field_name="product_id")
    warehouse_id = django_filters.NumberFilter(field_name="warehouse_id")
    movement_type = django_filters.CharFilter(field_name="movement_type")
    direction = django_filters.CharFilter(field_name="direction")
    reference_type = django_filters.CharFilter(field_name="reference_type")
    reason_id = django_filters.NumberFilter(field_name="reason_id")


class StockReservationFilter(django_filters.FilterSet):
    product_id = django_filters.NumberFilter(field_name="product_id")
    warehouse_id = django_filters.NumberFilter(field_name="warehouse_id")
    status = django_filters.CharFilter(field_name="status")
    reference_type = django_filters.CharFilter(field_name="reference_type")


class StockTransferFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    source_warehouse_id = django_filters.NumberFilter(field_name="source_warehouse_id")
    destination_warehouse_id = django_filters.NumberFilter(field_name="destination_warehouse_id")


class StockAdjustmentFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    reason_id = django_filters.NumberFilter(field_name="reason_id")
    warehouse_id = django_filters.NumberFilter(field_name="warehouse_id")


class StockCountFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    warehouse_id = django_filters.NumberFilter(field_name="warehouse_id")


class StockReasonFilter(django_filters.FilterSet):
    movement_type = django_filters.CharFilter(field_name="movement_type")
    is_active = django_filters.BooleanFilter(field_name="is_active")
    is_system = django_filters.BooleanFilter(field_name="is_system")
    search = django_filters.CharFilter(method="filter_search")

    def filter_search(self, queryset, name, value):
        term = (value or "").strip()
        if not term:
            return queryset
        return queryset.filter(Q(code__icontains=term) | Q(label__icontains=term))


class MovementReferenceFilter(django_filters.FilterSet):
    reference_type = django_filters.CharFilter(field_name="reference_type")
    claimed = django_filters.BooleanFilter(method="filter_claimed")

    def filter_claimed(self, queryset, name, value):
        if value is None:
            return queryset
        return queryset.filter(claimed_at__isnull=False) if value else queryset.filter(claimed_at__isnull=True)