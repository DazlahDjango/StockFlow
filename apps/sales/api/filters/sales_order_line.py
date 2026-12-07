# apps/sales/api/filters/sales_order_line.py

import django_filters

from apps.sales.constants import SalesOrderLineStatus
from apps.sales.models import SalesOrderLine

__all__ = ["SalesOrderLineFilter"]


class SalesOrderLineFilter(django_filters.FilterSet):
    order_id = django_filters.UUIDFilter(field_name="order_id")
    product_id = django_filters.UUIDFilter(field_name="product_id")
    product_variant_id = django_filters.UUIDFilter(field_name="product_variant_id")
    warehouse_id = django_filters.UUIDFilter(field_name="warehouse_id")
    unit_of_measure_id = django_filters.UUIDFilter(field_name="unit_of_measure_id")
    status = django_filters.CharFilter(method="filter_status")
    sku = django_filters.CharFilter(field_name="sku", lookup_expr="iexact")
    search = django_filters.CharFilter(method="filter_search")
    min_quantity = django_filters.NumberFilter(field_name="quantity_ordered", lookup_expr="gte")
    max_quantity = django_filters.NumberFilter(field_name="quantity_ordered", lookup_expr="lte")
    min_unit_price = django_filters.NumberFilter(field_name="unit_price", lookup_expr="gte")
    max_unit_price = django_filters.NumberFilter(field_name="unit_price", lookup_expr="lte")
    requiring_reservation = django_filters.BooleanFilter(method="filter_requiring_reservation")
    requiring_fulfilment = django_filters.BooleanFilter(method="filter_requiring_fulfilment")
    requiring_dispatch = django_filters.BooleanFilter(method="filter_requiring_dispatch")

    class Meta:
        model = SalesOrderLine
        fields = ("order_id", "product_id", "product_variant_id", "warehouse_id", "status", "sku")

    def filter_status(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in SalesOrderLineStatus.values for v in values):
            return queryset.none()
        return queryset.filter(status__in=values)

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.search(value)

    def filter_requiring_reservation(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.requiring_reservation()

    def filter_requiring_fulfilment(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.requiring_fulfilment()

    def filter_requiring_dispatch(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.requiring_dispatch()