# apps/suppliers/api/filters/note.py

import django_filters as filters

from apps.suppliers.api.filters.base import SupplierBaseFilter
from apps.suppliers.constants import SupplierNoteVisibility
from apps.suppliers.models import SupplierNote

__all__ = ["SupplierNoteFilter"]


class SupplierNoteFilter(SupplierBaseFilter):
    supplier = filters.UUIDFilter(field_name="supplier_id")
    visibility = filters.MultipleChoiceFilter(choices=SupplierNoteVisibility.choices)
    is_pinned = filters.BooleanFilter(field_name="is_pinned")

    class Meta:
        model = SupplierNote
        fields = ("supplier", "visibility", "is_pinned")

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.search_notes(value)