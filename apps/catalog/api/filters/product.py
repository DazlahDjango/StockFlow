# apps/catalog/api/filters/product.py

import django_filters
from django.db.models import Q

from apps.catalog.constants import CatalogStatus, ProductLifecycleStage, ProductType
from apps.catalog.models import Product

__all__ = ["ProductFilter"]


class ProductFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search", label="Search")
    sku = django_filters.CharFilter(field_name="sku", lookup_expr="iexact")
    sku_in = django_filters.BaseInFilter(field_name="sku", lookup_expr="in")
    slug = django_filters.CharFilter(field_name="slug", lookup_expr="iexact")
    barcode = django_filters.CharFilter(field_name="barcode", lookup_expr="iexact")
    category = django_filters.UUIDFilter(field_name="category_id")
    category_in = django_filters.BaseInFilter(field_name="category_id", lookup_expr="in")
    category_isnull = django_filters.BooleanFilter(field_name="category", lookup_expr="isnull")
    unit_of_measure = django_filters.UUIDFilter(field_name="unit_of_measure_id")
    product_type = django_filters.ChoiceFilter(choices=ProductType.choices)
    product_type_in = django_filters.BaseInFilter(field_name="product_type", lookup_expr="in")
    status = django_filters.ChoiceFilter(choices=CatalogStatus.choices)
    status_in = django_filters.BaseInFilter(field_name="status", lookup_expr="in")
    lifecycle_stage = django_filters.ChoiceFilter(choices=ProductLifecycleStage.choices)
    lifecycle_stage_in = django_filters.BaseInFilter(field_name="lifecycle_stage", lookup_expr="in")
    is_stock_tracked = django_filters.BooleanFilter(field_name="is_stock_tracked")
    is_purchasable = django_filters.BooleanFilter(field_name="is_purchasable")
    is_sellable = django_filters.BooleanFilter(field_name="is_sellable")
    is_featured = django_filters.BooleanFilter(field_name="is_featured")
    is_deleted = django_filters.BooleanFilter(field_name="is_deleted")
    cost_price_min = django_filters.NumberFilter(field_name="cost_price", lookup_expr="gte")
    cost_price_max = django_filters.NumberFilter(field_name="cost_price", lookup_expr="lte")
    sell_price_min = django_filters.NumberFilter(field_name="sell_price", lookup_expr="gte")
    sell_price_max = django_filters.NumberFilter(field_name="sell_price", lookup_expr="lte")
    currency = django_filters.CharFilter(field_name="currency", lookup_expr="iexact")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    updated_after = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="gte")
    updated_before = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="lte")

    class Meta:
        model = Product
        fields = (
            "search",
            "sku",
            "sku_in",
            "slug",
            "barcode",
            "category",
            "category_in",
            "category_isnull",
            "unit_of_measure",
            "product_type",
            "product_type_in",
            "status",
            "status_in",
            "lifecycle_stage",
            "lifecycle_stage_in",
            "is_stock_tracked",
            "is_purchasable",
            "is_sellable",
            "is_featured",
            "is_deleted",
            "cost_price_min",
            "cost_price_max",
            "sell_price_min",
            "sell_price_max",
            "currency",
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
        return queryset.filter(
            Q(name__icontains=term)
            | Q(sku__icontains=term)
            | Q(barcode__icontains=term)
            | Q(slug__icontains=term)
            | Q(short_description__icontains=term)
            | Q(description__icontains=term)
        )