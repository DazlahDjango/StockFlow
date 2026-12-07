from django_filters import rest_framework as filters

from apps.procurement.constants import ReceiptLineStatus
from apps.procurement.models import GoodsReceiptLine


class GoodsReceiptLineFilter(filters.FilterSet):
    goods_receipt = filters.UUIDFilter(field_name="goods_receipt_id")
    purchase_order_line = filters.UUIDFilter(field_name="purchase_order_line_id")
    product = filters.UUIDFilter(field_name="product_id")
    product_sku = filters.CharFilter(lookup_expr="iexact")
    unit_of_measure = filters.CharFilter(lookup_expr="iexact")
    status = filters.MultipleChoiceFilter(choices=ReceiptLineStatus.choices)
    search = filters.CharFilter(method="filter_search")
    created_after = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = GoodsReceiptLine
        fields = ("goods_receipt", "purchase_order_line", "product", "product_sku", "unit_of_measure", "status")

    def filter_search(self, queryset, name, value):
        return queryset.search(value)