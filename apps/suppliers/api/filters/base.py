# apps/suppliers/api/filters/base.py

import django_filters as filters

from apps.suppliers.constants import SupplierSortDirection, SupplierSortField

__all__ = ["SupplierBaseFilter"]


class SupplierBaseFilter(filters.FilterSet):
    created_from = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_to = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    updated_from = filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="gte")
    updated_to = filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="lte")
    is_deleted = filters.BooleanFilter(field_name="is_deleted", method="filter_is_deleted")
    search = filters.CharFilter(method="filter_search")
    sort_field = filters.ChoiceFilter(choices=SupplierSortField.choices, method="filter_noop")
    sort_direction = filters.ChoiceFilter(choices=SupplierSortDirection.choices, method="filter_noop")

    class Meta:
        abstract = True

    def filter_is_deleted(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.filter(is_deleted=True)
        return queryset.filter(is_deleted=False)

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        method = getattr(queryset, "search_suppliers", None)
        if callable(method):
            return method(value)
        return queryset

    def filter_noop(self, queryset, name, value):
        return queryset