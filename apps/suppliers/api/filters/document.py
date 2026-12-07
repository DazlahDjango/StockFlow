# apps/suppliers/api/filters/document.py

import django_filters as filters

from apps.suppliers.api.filters.base import SupplierBaseFilter
from apps.suppliers.constants import SupplierDocumentStatus, SupplierDocumentType
from apps.suppliers.models import SupplierDocument

__all__ = ["SupplierDocumentFilter"]


class SupplierDocumentFilter(SupplierBaseFilter):
    supplier = filters.UUIDFilter(field_name="supplier_id")
    document_type = filters.MultipleChoiceFilter(choices=SupplierDocumentType.choices)
    status = filters.MultipleChoiceFilter(choices=SupplierDocumentStatus.choices)
    is_verified = filters.BooleanFilter(field_name="is_verified")
    expiring_within_days = filters.NumberFilter(method="filter_expiring_within_days")
    expired = filters.BooleanFilter(method="filter_expired")
    has_expiry = filters.BooleanFilter(method="filter_has_expiry")

    class Meta:
        model = SupplierDocument
        fields = ("supplier", "document_type", "status", "is_verified", "expiring_within_days", "expired", "has_expiry")

    def filter_expiring_within_days(self, queryset, name, value):
        if value is None:
            return queryset
        return queryset.expiring_within_days(value)

    def filter_expired(self, queryset, name, value):
        if value is None:
            return queryset
        return queryset.already_expired() if value else queryset.without_expiry()

    def filter_has_expiry(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.exclude(expires_at__isnull=True)
        return queryset.filter(expires_at__isnull=True)

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.search_documents(value)