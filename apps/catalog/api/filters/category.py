# apps/catalog/api/filters/category.py

import django_filters
from django.db.models import Q

from apps.catalog.constants import CatalogStatus
from apps.catalog.models import Category

__all__ = ["CategoryFilter"]


class CategoryFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search", label="Search")
    status = django_filters.ChoiceFilter(choices=CatalogStatus.choices)
    status_in = django_filters.BaseInFilter(field_name="status", lookup_expr="in")
    parent = django_filters.UUIDFilter(field_name="parent_id")
    parent_isnull = django_filters.BooleanFilter(field_name="parent", lookup_expr="isnull")
    root_only = django_filters.BooleanFilter(method="filter_root_only")
    depth = django_filters.NumberFilter(field_name="depth")
    depth_min = django_filters.NumberFilter(field_name="depth", lookup_expr="gte")
    depth_max = django_filters.NumberFilter(field_name="depth", lookup_expr="lte")
    is_featured = django_filters.BooleanFilter(field_name="is_featured")
    is_deleted = django_filters.BooleanFilter(field_name="is_deleted")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    updated_after = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="gte")
    updated_before = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="lte")

    class Meta:
        model = Category
        fields = (
            "search",
            "status",
            "status_in",
            "parent",
            "parent_isnull",
            "root_only",
            "depth",
            "depth_min",
            "depth_max",
            "is_featured",
            "is_deleted",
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
        return queryset.filter(Q(name__icontains=term) | Q(slug__icontains=term) | Q(description__icontains=term))

    def filter_root_only(self, queryset, name, value):
        if value in (None, ""):
            return queryset
        if value:
            return queryset.filter(parent__isnull=True)
        return queryset