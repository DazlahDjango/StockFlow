from django_filters import rest_framework as filters

from apps.inventory.models import StockCountLine

__all__ = ["StockCountLineFilter"]


class StockCountLineFilter(filters.FilterSet):
    count = filters.UUIDFilter(field_name="count_id")
    product = filters.UUIDFilter(field_name="product_id")
    has_variance = filters.BooleanFilter(method="filter_has_variance")
    min_variance = filters.NumberFilter(field_name="variance", lookup_expr="gte")
    max_variance = filters.NumberFilter(field_name="variance", lookup_expr="lte")
    applied = filters.BooleanFilter(method="filter_applied")
    order = filters.OrderingFilter(fields=(("variance", "variance"), ("created_at", "created_at")))

    class Meta:
        model = StockCountLine
        fields = ("count", "product", "has_variance", "min_variance", "max_variance", "applied")

    def filter_has_variance(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.exclude(variance=0)

    def filter_applied(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.filter(applied_movement__isnull=False)
        return queryset.filter(applied_movement__isnull=True)