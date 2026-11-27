from django_filters import rest_framework as filters

from apps.inventory.constants import CountStatus
from apps.inventory.models import StockCount

__all__ = ["StockCountFilter"]


class StockCountFilter(filters.FilterSet):
    warehouse = filters.UUIDFilter(field_name="warehouse_id")
    status = filters.ChoiceFilter(choices=CountStatus.choices)
    statuses = filters.MultipleChoiceFilter(field_name="status", choices=CountStatus.choices)
    open_only = filters.BooleanFilter(method="filter_open_only")
    has_variance = filters.BooleanFilter(method="filter_has_variance")
    opened_after = filters.IsoDateTimeFilter(field_name="opened_at", lookup_expr="gte")
    opened_before = filters.IsoDateTimeFilter(field_name="opened_at", lookup_expr="lte")
    posted_after = filters.IsoDateTimeFilter(field_name="posted_at", lookup_expr="gte")
    posted_before = filters.IsoDateTimeFilter(field_name="posted_at", lookup_expr="lte")
    order = filters.OrderingFilter(fields=(("opened_at", "opened_at"), ("posted_at", "posted_at")))

    class Meta:
        model = StockCount
        fields = ("warehouse", "status", "statuses", "open_only", "has_variance", "opened_after", "opened_before", "posted_after", "posted_before")

    def filter_open_only(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.open()

    def filter_has_variance(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.with_non_zero_variance()