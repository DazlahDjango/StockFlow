from django_filters import rest_framework as filters

from apps.procurement.models import PurchaseRequestLine


class PurchaseRequestLineFilter(filters.FilterSet):
    purchase_request = filters.UUIDFilter(field_name="purchase_request_id")
    product = filters.UUIDFilter(field_name="product_id")
    product_sku = filters.CharFilter(lookup_expr="iexact")
    unit_of_measure = filters.CharFilter(lookup_expr="iexact")
    search = filters.CharFilter(method="filter_search")
    created_after = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = PurchaseRequestLine
        fields = ("purchase_request", "product", "product_sku", "unit_of_measure")

    def filter_search(self, queryset, name, value):
        return queryset.search(value)