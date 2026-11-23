from django.db.models import Q
from django_filters import rest_framework as filters

from apps.accounts.api.filters.base import BaseFilterSet, DateRangeFilterMixin, SearchFilterMixin, SoftDeleteFilterMixin
from apps.accounts.models.permission import Permission


class PermissionFilter(SearchFilterMixin, DateRangeFilterMixin, SoftDeleteFilterMixin, BaseFilterSet):
    code = filters.CharFilter(field_name="code", lookup_expr="iexact")
    code_contains = filters.CharFilter(field_name="code", lookup_expr="icontains")
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    resource = filters.CharFilter(field_name="resource", lookup_expr="iexact")
    action = filters.CharFilter(field_name="action", lookup_expr="iexact")
    is_system = filters.BooleanFilter(field_name="is_system")
    is_active = filters.BooleanFilter(field_name="is_active")
    tenant = filters.UUIDFilter(method="filter_by_tenant")
    system_only = filters.BooleanFilter(method="filter_system_only")
    ordering = filters.OrderingFilter(fields=(("code", "code"), ("resource", "resource"), ("action", "action"), ("created_at", "created_at")))

    class Meta:
        model = Permission
        fields = ()

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        term = value.strip()
        return queryset.filter(Q(code__icontains=term) | Q(name__icontains=term) | Q(description__icontains=term))

    def filter_by_tenant(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(Q(tenant_id=value) | Q(tenant__isnull=True, is_system=True))

    def filter_system_only(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.filter(tenant__isnull=True, is_system=True)
        return queryset.filter(is_system=False)