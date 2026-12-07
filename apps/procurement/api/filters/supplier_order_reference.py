from django_filters import rest_framework as filters

from apps.procurement.constants import SupplierOrderReferenceStatus
from apps.procurement.models import SupplierOrderReference


class SupplierOrderReferenceFilter(filters.FilterSet):
    status = filters.MultipleChoiceFilter(choices=SupplierOrderReferenceStatus.choices)
    purchase_order = filters.UUIDFilter(field_name="purchase_order_id")
    supplier = filters.UUIDFilter(field_name="supplier_id")
    reference = filters.CharFilter(lookup_expr="iexact")
    search = filters.CharFilter(method="filter_search")
    created_after = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = SupplierOrderReference
        fields = ("status", "purchase_order", "supplier", "reference")

    def filter_search(self, queryset, name, value):
        return queryset.search(value)