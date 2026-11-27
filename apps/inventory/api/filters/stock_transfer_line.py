from django_filters import rest_framework as filters

from apps.inventory.models import StockTransferLine

__all__ = ["StockTransferLineFilter"]


class StockTransferLineFilter(filters.FilterSet):
    transfer = filters.UUIDFilter(field_name="transfer_id")
    product = filters.UUIDFilter(field_name="product_id")
    min_quantity = filters.NumberFilter(field_name="quantity", lookup_expr="gte")
    max_quantity = filters.NumberFilter(field_name="quantity", lookup_expr="lte")
    order = filters.OrderingFilter(fields=(("quantity", "quantity"), ("created_at", "created_at")))

    class Meta:
        model = StockTransferLine
        fields = ("transfer", "product", "min_quantity", "max_quantity")