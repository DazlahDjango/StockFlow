# apps/reporting/api/filters/supplier.py
import django_filters
from django.db.models import Q

__all__ = ["SupplierFilter", "SupplierContactFilter", "SupplierDocumentFilter", "SupplierCategoryFilter", "SupplierBankAccountFilter"]


class SupplierFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    supplier_type = django_filters.CharFilter(field_name="type")
    risk_level = django_filters.CharFilter(field_name="risk_level")
    country = django_filters.CharFilter(field_name="country")
    currency = django_filters.CharFilter(field_name="currency")
    payment_term = django_filters.CharFilter(field_name="payment_term")
    is_preferred = django_filters.BooleanFilter(field_name="is_preferred")
    is_blocked_for_procurement = django_filters.BooleanFilter(field_name="is_blocked_for_procurement")
    category_id = django_filters.NumberFilter(method="filter_category")
    search = django_filters.CharFilter(method="filter_search")

    def filter_category(self, queryset, name, value):
        if value is None:
            return queryset
        return queryset.filter(categories__pk=value).distinct()

    def filter_search(self, queryset, name, value):
        term = (value or "").strip()
        if not term:
            return queryset
        return queryset.filter(Q(name__icontains=term) | Q(code__icontains=term))


class SupplierContactFilter(django_filters.FilterSet):
    role = django_filters.CharFilter(field_name="role")
    supplier_id = django_filters.NumberFilter(field_name="supplier_id")
    is_primary = django_filters.BooleanFilter(field_name="is_primary")
    receives_notifications = django_filters.BooleanFilter(field_name="receives_notifications")


class SupplierDocumentFilter(django_filters.FilterSet):
    document_type = django_filters.CharFilter(field_name="document_type")
    status = django_filters.CharFilter(field_name="status")
    supplier_id = django_filters.NumberFilter(field_name="supplier_id")
    expiring_within_days = django_filters.NumberFilter(method="filter_expiring")

    def filter_expiring(self, queryset, name, value):
        if value is None or value <= 0:
            return queryset
        from datetime import timedelta
        from django.utils import timezone
        today = timezone.now().date()
        cutoff = today + timedelta(days=value)
        return queryset.filter(expires_at__gte=today, expires_at__lte=cutoff)


class SupplierCategoryFilter(django_filters.FilterSet):
    is_active = django_filters.BooleanFilter(field_name="is_active")


class SupplierBankAccountFilter(django_filters.FilterSet):
    account_type = django_filters.CharFilter(field_name="account_type")
    currency = django_filters.CharFilter(field_name="currency")
    supplier_id = django_filters.NumberFilter(field_name="supplier_id")
    is_verified = django_filters.BooleanFilter(field_name="is_verified")
    is_primary = django_filters.BooleanFilter(field_name="is_primary")