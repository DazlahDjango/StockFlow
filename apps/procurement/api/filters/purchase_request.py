from django_filters import rest_framework as filters

from apps.procurement.constants import PurchaseRequestStatus
from apps.procurement.models import PurchaseRequest


class PurchaseRequestFilter(filters.FilterSet):
    status = filters.MultipleChoiceFilter(choices=PurchaseRequestStatus.choices)
    warehouse = filters.UUIDFilter(field_name="warehouse_id")
    preferred_supplier = filters.UUIDFilter(field_name="preferred_supplier_id")
    requested_by = filters.UUIDFilter(field_name="requested_by_id")
    converted_order = filters.UUIDFilter(field_name="converted_order_id")
    currency = filters.CharFilter(lookup_expr="iexact")
    search = filters.CharFilter(method="filter_search")
    created_after = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    updated_after = filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="gte")
    updated_before = filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="lte")

    class Meta:
        model = PurchaseRequest
        fields = ("status", "warehouse", "preferred_supplier", "requested_by", "converted_order", "currency")

    def filter_search(self, queryset, name, value):
        return queryset.search(value)