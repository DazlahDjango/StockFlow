# apps/suppliers/api/filters/contact.py

import django_filters as filters
from django.db.models import Q
from apps.suppliers.api.filters.base import SupplierBaseFilter
from apps.suppliers.constants import SupplierContactRole
from apps.suppliers.models import SupplierContact

__all__ = ["SupplierContactFilter"]


class SupplierContactFilter(SupplierBaseFilter):
    supplier = filters.UUIDFilter(field_name="supplier_id")
    role = filters.MultipleChoiceFilter(choices=SupplierContactRole.choices)
    is_primary = filters.BooleanFilter(field_name="is_primary")
    receives_notifications = filters.BooleanFilter(field_name="receives_notifications")
    email = filters.CharFilter(field_name="email", lookup_expr="iexact")
    phone = filters.CharFilter(method="filter_phone")
    department = filters.CharFilter(field_name="department", lookup_expr="icontains")
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")

    class Meta:
        model = SupplierContact
        fields = ("supplier", "role", "is_primary", "receives_notifications", "email", "phone", "department", "name")

    def filter_phone(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(Q(phone=value) | Q(mobile=value))

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.search_contacts(value)
