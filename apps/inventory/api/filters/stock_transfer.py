from django_filters import rest_framework as filters

from apps.inventory.constants import TransferStatus
from apps.inventory.models import StockTransfer

__all__ = ["StockTransferFilter"]


class StockTransferFilter(filters.FilterSet):
    source_warehouse = filters.UUIDFilter(field_name="source_warehouse_id")
    destination_warehouse = filters.UUIDFilter(field_name="destination_warehouse_id")
    warehouse = filters.UUIDFilter(method="filter_warehouse")
    status = filters.ChoiceFilter(choices=TransferStatus.choices)
    statuses = filters.MultipleChoiceFilter(field_name="status", choices=TransferStatus.choices)
    open_only = filters.BooleanFilter(method="filter_open_only")
    completed_after = filters.IsoDateTimeFilter(field_name="completed_at", lookup_expr="gte")
    completed_before = filters.IsoDateTimeFilter(field_name="completed_at", lookup_expr="lte")
    created_after = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    order = filters.OrderingFilter(fields=(("created_at", "created_at"), ("completed_at", "completed_at")))

    class Meta:
        model = StockTransfer
        fields = ("source_warehouse", "destination_warehouse", "warehouse", "status", "statuses", "open_only", "completed_after", "completed_before", "created_after", "created_before")

    def filter_warehouse(self, queryset, name, value):
        if value is None:
            return queryset
        return queryset.for_warehouse(value)

    def filter_open_only(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.open()