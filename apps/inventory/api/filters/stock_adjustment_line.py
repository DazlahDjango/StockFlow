from django_filters import rest_framework as filters

from apps.inventory.models import StockAdjustmentLine

__all__ = ["StockAdjustmentLineFilter"]


class StockAdjustmentLineFilter(filters.FilterSet):
    adjustment = filters.UUIDFilter(field_name="adjustment_id")
    product = filters.UUIDFilter(field_name="product_id")
    applied = filters.BooleanFilter(method="filter_applied")
    min_quantity = filters.NumberFilter(field_name="quantity", lookup_expr="gte")
    max_quantity = filters.NumberFilter(field_name="quantity", lookup_expr="lte")
    order = filters.OrderingFilter(fields=(("quantity", "quantity"), ("created_at", "created_at")))

    class Meta:
        model = StockAdjustmentLine
        fields = ("adjustment", "product", "applied", "min_quantity", "max_quantity")

    def filter_applied(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.filter(applied_movement__isnull=False)
        return queryset.filter(applied_movement__isnull=True)