from django_filters import rest_framework as filters

from apps.procurement.models import PurchaseOrderLine


class PurchaseOrderLineFilter(filters.FilterSet):
    purchase_order = filters.UUIDFilter(field_name="purchase_order_id")
    product = filters.UUIDFilter(field_name="product_id")
    product_sku = filters.CharFilter(lookup_expr="iexact")
    unit_of_measure = filters.CharFilter(lookup_expr="iexact")
    has_outstanding = filters.BooleanFilter(method="filter_outstanding")
    fully_received = filters.BooleanFilter(method="filter_fully_received")
    partially_received = filters.BooleanFilter(method="filter_partially_received")
    search = filters.CharFilter(method="filter_search")
    created_after = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = PurchaseOrderLine
        fields = ("purchase_order", "product", "product_sku", "unit_of_measure")

    def filter_outstanding(self, queryset, name, value):
        if value is True:
            return queryset.outstanding()
        return queryset

    def filter_fully_received(self, queryset, name, value):
        if value is True:
            return queryset.fully_received()
        return queryset

    def filter_partially_received(self, queryset, name, value):
        if value is True:
            return queryset.partially_received()
        return queryset

    def filter_search(self, queryset, name, value):
        return queryset.search(value)