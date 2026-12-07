# apps/suppliers/api/filters/category.py

import django_filters as filters

from apps.suppliers.api.filters.base import SupplierBaseFilter
from apps.suppliers.models import SupplierCategory

__all__ = ["SupplierCategoryFilter"]


class SupplierCategoryFilter(SupplierBaseFilter):
    parent = filters.UUIDFilter(field_name="parent_id")
    is_active = filters.BooleanFilter(field_name="is_active")
    root = filters.BooleanFilter(method="filter_root")
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    slug = filters.CharFilter(field_name="slug", lookup_expr="iexact")

    class Meta:
        model = SupplierCategory
        fields = ("parent", "is_active", "root", "name", "slug")

    def filter_root(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.filter(parent__isnull=True)
        return queryset.filter(parent__isnull=False)

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.search_categories(value)