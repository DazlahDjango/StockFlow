# apps/reporting/api/filters/category.py
import django_filters
from django.db.models import Q

__all__ = ["CategoryFilter", "UnitOfMeasureFilter"]


class CategoryFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    parent_id = django_filters.NumberFilter(field_name="parent_id")
    depth = django_filters.NumberFilter(field_name="depth")
    search = django_filters.CharFilter(method="filter_search")

    def filter_search(self, queryset, name, value):
        term = (value or "").strip()
        if not term:
            return queryset
        return queryset.filter(Q(name__icontains=term) | Q(slug__icontains=term))


class UnitOfMeasureFilter(django_filters.FilterSet):
    uom_type = django_filters.CharFilter(field_name="uom_type")
    status = django_filters.CharFilter(field_name="status")
    is_base_unit = django_filters.BooleanFilter(field_name="is_base_unit")
    is_default = django_filters.BooleanFilter(field_name="is_default")