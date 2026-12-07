from django_filters import rest_framework as filters

from apps.procurement.constants import GoodsReceiptStatus
from apps.procurement.models import GoodsReceipt


class GoodsReceiptFilter(filters.FilterSet):
    status = filters.MultipleChoiceFilter(choices=GoodsReceiptStatus.choices)
    purchase_order = filters.UUIDFilter(field_name="purchase_order_id")
    supplier = filters.UUIDFilter(field_name="supplier_id")
    warehouse = filters.UUIDFilter(field_name="warehouse_id")
    received_by = filters.UUIDFilter(field_name="received_by_id")
    posted_by = filters.UUIDFilter(field_name="posted_by_id")
    tracking_number = filters.CharFilter(lookup_expr="iexact")
    received_after = filters.IsoDateTimeFilter(field_name="received_at", lookup_expr="gte")
    received_before = filters.IsoDateTimeFilter(field_name="received_at", lookup_expr="lte")
    posted_after = filters.IsoDateTimeFilter(field_name="posted_at", lookup_expr="gte")
    posted_before = filters.IsoDateTimeFilter(field_name="posted_at", lookup_expr="lte")
    search = filters.CharFilter(method="filter_search")
    created_after = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = GoodsReceipt
        fields = ("status", "purchase_order", "supplier", "warehouse", "received_by", "posted_by", "tracking_number")

    def filter_search(self, queryset, name, value):
        return queryset.search(value)