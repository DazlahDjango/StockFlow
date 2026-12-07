# apps/sales/api/filters/return_order_line.py

import django_filters

from apps.sales.constants import ReturnDisposition
from apps.sales.models import ReturnOrderLine

__all__ = ["ReturnOrderLineFilter"]


class ReturnOrderLineFilter(django_filters.FilterSet):
    return_order_id = django_filters.UUIDFilter(field_name="return_order_id")
    order_line_id = django_filters.UUIDFilter(field_name="order_line_id")
    product_id = django_filters.UUIDFilter(field_name="product_id")
    product_variant_id = django_filters.UUIDFilter(field_name="product_variant_id")
    warehouse_id = django_filters.UUIDFilter(field_name="warehouse_id")
    disposition = django_filters.CharFilter(method="filter_disposition")
    sku = django_filters.CharFilter(field_name="sku", lookup_expr="iexact")
    search = django_filters.CharFilter(method="filter_search")
    requiring_disposition = django_filters.BooleanFilter(method="filter_requiring_disposition")

    class Meta:
        model = ReturnOrderLine
        fields = ("return_order_id", "order_line_id", "product_id", "warehouse_id", "disposition", "sku")

    def filter_disposition(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in ReturnDisposition.values for v in values):
            return queryset.none()
        return queryset.filter(disposition__in=values)

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.search(value)

    def filter_requiring_disposition(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.requiring_disposition()