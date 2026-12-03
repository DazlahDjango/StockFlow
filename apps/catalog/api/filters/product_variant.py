# apps/catalog/api/filters/product_variant.py

import django_filters
from django.db.models import Q

from apps.catalog.constants import VariantStatus
from apps.catalog.models import ProductVariant

__all__ = ["ProductVariantFilter"]


class ProductVariantFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search", label="Search")
    product = django_filters.UUIDFilter(field_name="product_id")
    product_sku = django_filters.CharFilter(field_name="product__sku", lookup_expr="iexact")
    sku = django_filters.CharFilter(field_name="sku", lookup_expr="iexact")
    sku_in = django_filters.BaseInFilter(field_name="sku", lookup_expr="in")
    barcode = django_filters.CharFilter(field_name="barcode", lookup_expr="iexact")
    status = django_filters.ChoiceFilter(choices=VariantStatus.choices)
    status_in = django_filters.BaseInFilter(field_name="status", lookup_expr="in")
    is_default = django_filters.BooleanFilter(field_name="is_default")
    is_stock_tracked = django_filters.BooleanFilter(field_name="is_stock_tracked")
    is_deleted = django_filters.BooleanFilter(field_name="is_deleted")
    cost_price_min = django_filters.NumberFilter(field_name="cost_price", lookup_expr="gte")
    cost_price_max = django_filters.NumberFilter(field_name="cost_price", lookup_expr="lte")
    sell_price_min = django_filters.NumberFilter(field_name="sell_price", lookup_expr="gte")
    sell_price_max = django_filters.NumberFilter(field_name="sell_price", lookup_expr="lte")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    updated_after = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="gte")
    updated_before = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="lte")

    class Meta:
        model = ProductVariant
        fields = (
            "search",
            "product",
            "product_sku",
            "sku",
            "sku_in",
            "barcode",
            "status",
            "status_in",
            "is_default",
            "is_stock_tracked",
            "is_deleted",
            "cost_price_min",
            "cost_price_max",
            "sell_price_min",
            "sell_price_max",
            "created_after",
            "created_before",
            "updated_after",
            "updated_before",
        )

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        term = value.strip()
        if not term:
            return queryset
        return queryset.filter(Q(name__icontains=term) | Q(sku__icontains=term) | Q(barcode__icontains=term) | Q(product__name__icontains=term))