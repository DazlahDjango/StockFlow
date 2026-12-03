# apps/catalog/api/filters/unit_of_measure.py

import django_filters
from django.db.models import Q

from apps.catalog.constants import CatalogStatus, UnitOfMeasureType
from apps.catalog.models import UnitOfMeasure

__all__ = ["UnitOfMeasureFilter"]


class UnitOfMeasureFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search", label="Search")
    code = django_filters.CharFilter(field_name="code", lookup_expr="iexact")
    code_in = django_filters.BaseInFilter(field_name="code", lookup_expr="in")
    uom_type = django_filters.ChoiceFilter(choices=UnitOfMeasureType.choices)
    uom_type_in = django_filters.BaseInFilter(field_name="uom_type", lookup_expr="in")
    status = django_filters.ChoiceFilter(choices=CatalogStatus.choices)
    status_in = django_filters.BaseInFilter(field_name="status", lookup_expr="in")
    is_base_unit = django_filters.BooleanFilter(field_name="is_base_unit")
    is_default = django_filters.BooleanFilter(field_name="is_default")
    is_deleted = django_filters.BooleanFilter(field_name="is_deleted")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    updated_after = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="gte")
    updated_before = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="lte")

    class Meta:
        model = UnitOfMeasure
        fields = (
            "search",
            "code",
            "code_in",
            "uom_type",
            "uom_type_in",
            "status",
            "status_in",
            "is_base_unit",
            "is_default",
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
        return queryset.filter(Q(name__icontains=term) | Q(code__icontains=term) | Q(symbol__icontains=term))