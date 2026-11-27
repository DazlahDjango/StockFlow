from django_filters import rest_framework as filters

from apps.inventory.models import StockBalance

__all__ = ["StockBalanceFilter"]


class StockBalanceFilter(filters.FilterSet):
    product = filters.UUIDFilter(field_name="product_id")
    warehouse = filters.UUIDFilter(field_name="warehouse_id")
    has_stock = filters.BooleanFilter(method="filter_has_stock")
    min_on_hand = filters.NumberFilter(field_name="quantity_on_hand", lookup_expr="gte")
    max_on_hand = filters.NumberFilter(field_name="quantity_on_hand", lookup_expr="lte")
    min_reserved = filters.NumberFilter(field_name="quantity_reserved", lookup_expr="gte")
    max_reserved = filters.NumberFilter(field_name="quantity_reserved", lookup_expr="lte")
    available_only = filters.BooleanFilter(method="filter_available_only")
    order = filters.OrderingFilter(fields=(("quantity_on_hand", "quantity_on_hand"), ("quantity_reserved", "quantity_reserved"), ("updated_at", "updated_at")))

    class Meta:
        model = StockBalance
        fields = ("product", "warehouse", "has_stock", "min_on_hand", "max_on_hand", "min_reserved", "max_reserved", "available_only")

    def filter_has_stock(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.with_stock()

    def filter_available_only(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.with_available()