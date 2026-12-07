from django_filters import rest_framework as filters

from apps.procurement.constants import PurchaseOrderPriority, PurchaseOrderStatus
from apps.procurement.models import PurchaseOrder


class PurchaseOrderFilter(filters.FilterSet):
    status = filters.MultipleChoiceFilter(choices=PurchaseOrderStatus.choices)
    priority = filters.MultipleChoiceFilter(choices=PurchaseOrderPriority.choices)
    supplier = filters.UUIDFilter(field_name="supplier_id")
    destination_warehouse = filters.UUIDFilter(field_name="destination_warehouse_id")
    source_request = filters.UUIDFilter(field_name="source_request_id")
    approved_by = filters.UUIDFilter(field_name="approved_by_id")
    requested_by = filters.UUIDFilter(field_name="requested_by_id")
    currency = filters.CharFilter(lookup_expr="iexact")
    expected_delivery_after = filters.DateFilter(field_name="expected_delivery_date", lookup_expr="gte")
    expected_delivery_before = filters.DateFilter(field_name="expected_delivery_date", lookup_expr="lte")
    overdue = filters.BooleanFilter(method="filter_overdue")
    search = filters.CharFilter(method="filter_search")
    created_after = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    updated_after = filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="gte")
    updated_before = filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="lte")

    class Meta:
        model = PurchaseOrder
        fields = ("status", "priority", "supplier", "destination_warehouse", "source_request", "approved_by", "requested_by", "currency")

    def filter_overdue(self, queryset, name, value):
        from django.utils import timezone
        if value is True:
            return queryset.overdue(timezone.now().date())
        return queryset

    def filter_search(self, queryset, name, value):
        return queryset.search(value)