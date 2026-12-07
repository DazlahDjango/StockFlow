# apps/suppliers/api/filters/bank_account.py

import django_filters as filters

from apps.suppliers.api.filters.base import SupplierBaseFilter
from apps.suppliers.constants import SupplierBankAccountType
from apps.suppliers.models import SupplierBankAccount

__all__ = ["SupplierBankAccountFilter"]


class SupplierBankAccountFilter(SupplierBaseFilter):
    supplier = filters.UUIDFilter(field_name="supplier_id")
    account_type = filters.MultipleChoiceFilter(choices=SupplierBankAccountType.choices)
    is_primary = filters.BooleanFilter(field_name="is_primary")
    is_verified = filters.BooleanFilter(field_name="is_verified")
    currency = filters.CharFilter(field_name="currency", lookup_expr="iexact")
    bank_name = filters.CharFilter(field_name="bank_name", lookup_expr="icontains")

    class Meta:
        model = SupplierBankAccount
        fields = ("supplier", "account_type", "is_primary", "is_verified", "currency", "bank_name")

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.search_bank_accounts(value)