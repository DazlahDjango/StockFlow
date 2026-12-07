# apps/sales/api/filters/sales_note.py

import django_filters
from django.db.models import Q
from apps.sales.constants import SalesNoteType, SalesNoteVisibility
from apps.sales.models import SalesNote

__all__ = ["SalesNoteFilter"]


class SalesNoteFilter(django_filters.FilterSet):
    order_id = django_filters.UUIDFilter(field_name="order_id")
    customer_id = django_filters.UUIDFilter(field_name="customer_id")
    note_type = django_filters.CharFilter(method="filter_note_type")
    visibility = django_filters.CharFilter(method="filter_visibility")
    pinned = django_filters.BooleanFilter(field_name="pinned")
    search = django_filters.CharFilter(method="filter_search")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = SalesNote
        fields = ("order_id", "customer_id", "note_type", "visibility", "pinned")

    def filter_note_type(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in SalesNoteType.values for v in values):
            return queryset.none()
        return queryset.filter(note_type__in=values)

    def filter_visibility(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in SalesNoteVisibility.values for v in values):
            return queryset.none()
        return queryset.filter(visibility__in=values)

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(Q(title__icontains=value) | Q(body__icontains=value))