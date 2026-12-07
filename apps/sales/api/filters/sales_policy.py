# apps/sales/api/filters/sales_policy.py

import django_filters
from django.db.models import Q
from apps.sales.constants import SalesConfigKey
from apps.sales.models import SalesPolicy

__all__ = ["SalesPolicyFilter"]


class SalesPolicyFilter(django_filters.FilterSet):
    key = django_filters.CharFilter(method="filter_key")
    group = django_filters.CharFilter(field_name="group", lookup_expr="iexact")
    is_enabled = django_filters.BooleanFilter(field_name="is_enabled")
    is_required = django_filters.BooleanFilter(field_name="is_required")
    is_overridable = django_filters.BooleanFilter(field_name="is_overridable")
    search = django_filters.CharFilter(method="filter_search")

    class Meta:
        model = SalesPolicy
        fields = ("key", "group", "is_enabled", "is_required", "is_overridable")

    def filter_key(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in SalesConfigKey.values for v in values):
            return queryset.none()
        return queryset.filter(key__in=values)

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(Q(title__icontains=value) | Q(body__icontains=value))