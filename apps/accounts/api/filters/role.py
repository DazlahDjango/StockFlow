from django.db.models import Q
from django_filters import rest_framework as filters

from apps.accounts.api.filters.base import BaseFilterSet, DateRangeFilterMixin, SearchFilterMixin, SoftDeleteFilterMixin
from apps.accounts.constants import UserType
from apps.accounts.models.role import Role


class RoleFilter(SearchFilterMixin, DateRangeFilterMixin, SoftDeleteFilterMixin, BaseFilterSet):
    code = filters.CharFilter(field_name="code", lookup_expr="iexact")
    code_contains = filters.CharFilter(field_name="code", lookup_expr="icontains")
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    user_type = filters.MultipleChoiceFilter(choices=UserType.choices)
    is_system = filters.BooleanFilter(field_name="is_system")
    is_default = filters.BooleanFilter(field_name="is_default")
    is_active = filters.BooleanFilter(field_name="is_active")
    tenant = filters.UUIDFilter(field_name="tenant_id")
    has_permission = filters.CharFilter(method="filter_has_permission")
    ordering = filters.OrderingFilter(fields=(("name", "name"), ("code", "code"), ("created_at", "created_at")))

    class Meta:
        model = Role
        fields = ()

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        term = value.strip()
        return queryset.filter(Q(code__icontains=term) | Q(name__icontains=term) | Q(description__icontains=term))

    def filter_has_permission(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(permissions__code=value).distinct()