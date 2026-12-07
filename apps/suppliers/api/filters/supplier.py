# apps/suppliers/api/filters/supplier.py

import django_filters as filters
from django.db.models import Q

from apps.suppliers.api.filters.base import SupplierBaseFilter
from apps.suppliers.constants import (
    SUPPLIER_SEARCHABLE_FIELDS,
    SupplierPaymentTerm,
    SupplierRiskLevel,
    SupplierStatus,
    SupplierType,
)
from apps.suppliers.models import Supplier

__all__ = ["SupplierFilter"]


class SupplierFilter(SupplierBaseFilter):
    status = filters.MultipleChoiceFilter(choices=SupplierStatus.choices)
    type = filters.MultipleChoiceFilter(choices=SupplierType.choices)
    risk_level = filters.MultipleChoiceFilter(choices=SupplierRiskLevel.choices)
    payment_term = filters.MultipleChoiceFilter(choices=SupplierPaymentTerm.choices)
    currency = filters.CharFilter(field_name="currency", lookup_expr="iexact")
    country = filters.CharFilter(field_name="country", lookup_expr="iexact")
    is_preferred = filters.BooleanFilter(field_name="is_preferred")
    is_blocked_for_procurement = filters.BooleanFilter(field_name="is_blocked_for_procurement")
    category = filters.UUIDFilter(field_name="categories__pk")
    tag = filters.CharFilter(method="filter_tag")
    capability = filters.CharFilter(method="filter_capability")
    code = filters.CharFilter(field_name="code", lookup_expr="iexact")
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    email = filters.CharFilter(field_name="email", lookup_expr="iexact")
    tax_id = filters.CharFilter(field_name="tax_id", lookup_expr="iexact")
    vat_number = filters.CharFilter(field_name="vat_number", lookup_expr="iexact")

    class Meta:
        model = Supplier
        fields = (
            "status",
            "type",
            "risk_level",
            "payment_term",
            "currency",
            "country",
            "is_preferred",
            "is_blocked_for_procurement",
            "category",
            "tag",
            "capability",
            "code",
            "name",
            "email",
            "tax_id",
            "vat_number",
        )

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        text = str(value).strip()
        if not text:
            return queryset
        query = Q()
        for field in SUPPLIER_SEARCHABLE_FIELDS:
            query |= Q(**{f"{field}__icontains": text})
        return queryset.filter(query)

    def filter_tag(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(tags__contains=[value])

    def filter_capability(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(capabilities__contains=[value])