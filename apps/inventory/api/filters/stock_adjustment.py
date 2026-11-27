from django_filters import rest_framework as filters

from apps.inventory.constants import AdjustmentStatus
from apps.inventory.models import StockAdjustment

__all__ = ["StockAdjustmentFilter"]


class StockAdjustmentFilter(filters.FilterSet):
    warehouse = filters.UUIDFilter(field_name="warehouse_id")
    reason = filters.UUIDFilter(field_name="reason_id")
    status = filters.ChoiceFilter(choices=AdjustmentStatus.choices)
    statuses = filters.MultipleChoiceFilter(field_name="status", choices=AdjustmentStatus.choices)
    open_only = filters.BooleanFilter(method="filter_open_only")
    pending_approval = filters.BooleanFilter(method="filter_pending_approval")
    posted_after = filters.IsoDateTimeFilter(field_name="posted_at", lookup_expr="gte")
    posted_before = filters.IsoDateTimeFilter(field_name="posted_at", lookup_expr="lte")
    created_after = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    order = filters.OrderingFilter(fields=(("created_at", "created_at"), ("posted_at", "posted_at")))

    class Meta:
        model = StockAdjustment
        fields = ("warehouse", "reason", "status", "statuses", "open_only", "pending_approval", "posted_after", "posted_before", "created_after", "created_before")

    def filter_open_only(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.open()

    def filter_pending_approval(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.pending_approval()