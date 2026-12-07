# apps/suppliers/api/filters/address.py

import django_filters as filters

from apps.suppliers.api.filters.base import SupplierBaseFilter
from apps.suppliers.constants import SupplierAddressType
from apps.suppliers.models import SupplierAddress

__all__ = ["SupplierAddressFilter"]


class SupplierAddressFilter(SupplierBaseFilter):
    supplier = filters.UUIDFilter(field_name="supplier_id")
    address_type = filters.MultipleChoiceFilter(choices=SupplierAddressType.choices)
    is_default = filters.BooleanFilter(field_name="is_default")
    country = filters.CharFilter(field_name="country", lookup_expr="iexact")
    city = filters.CharFilter(field_name="city", lookup_expr="icontains")
    state = filters.CharFilter(field_name="state", lookup_expr="icontains")
    postal_code = filters.CharFilter(field_name="postal_code", lookup_expr="iexact")

    class Meta:
        model = SupplierAddress
        fields = ("supplier", "address_type", "is_default", "country", "city", "state", "postal_code")

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.search_addresses(value)