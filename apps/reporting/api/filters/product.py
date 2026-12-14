# apps/reporting/api/filters/product.py
import django_filters
from django.db.models import Q

__all__ = ["ProductFilter", "ProductVariantFilter", "ProductAttributeFilter", "ProductImageFilter"]


class ProductFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    product_type = django_filters.CharFilter(field_name="product_type")
    lifecycle_stage = django_filters.CharFilter(field_name="lifecycle_stage")
    category_id = django_filters.NumberFilter(field_name="category_id")
    is_stock_tracked = django_filters.BooleanFilter(field_name="is_stock_tracked")
    is_purchasable = django_filters.BooleanFilter(field_name="is_purchasable")
    is_sellable = django_filters.BooleanFilter(field_name="is_sellable")
    search = django_filters.CharFilter(method="filter_search")

    def filter_search(self, queryset, name, value):
        term = (value or "").strip()
        if not term:
            return queryset
        return queryset.filter(Q(name__icontains=term) | Q(sku__icontains=term))


class ProductVariantFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    product_id = django_filters.NumberFilter(field_name="product_id")
    is_stock_tracked = django_filters.BooleanFilter(field_name="is_stock_tracked")
    is_default = django_filters.BooleanFilter(field_name="is_default")
    search = django_filters.CharFilter(method="filter_search")

    def filter_search(self, queryset, name, value):
        term = (value or "").strip()
        if not term:
            return queryset
        return queryset.filter(Q(name__icontains=term) | Q(sku__icontains=term))


class ProductAttributeFilter(django_filters.FilterSet):
    scope = django_filters.CharFilter(field_name="scope")
    value_type = django_filters.CharFilter(field_name="value_type")
    status = django_filters.CharFilter(field_name="status")
    is_required = django_filters.BooleanFilter(field_name="is_required")
    is_filterable = django_filters.BooleanFilter(field_name="is_filterable")


class ProductImageFilter(django_filters.FilterSet):
    role = django_filters.CharFilter(field_name="role")
    product_id = django_filters.NumberFilter(field_name="product_id")
    variant_id = django_filters.NumberFilter(field_name="variant_id")