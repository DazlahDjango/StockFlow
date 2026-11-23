from django_filters import rest_framework as filters

from apps.accounts.api.filters.base import BaseFilterSet, DateRangeFilterMixin, SoftDeleteFilterMixin
from apps.accounts.constants import APIKeyStatus
from apps.accounts.models.api_key import APIKey


class APIKeyFilter(DateRangeFilterMixin, SoftDeleteFilterMixin, BaseFilterSet):
    user = filters.UUIDFilter(field_name="user_id")
    tenant = filters.UUIDFilter(field_name="tenant_id")
    prefix = filters.CharFilter(field_name="prefix", lookup_expr="iexact")
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    status = filters.MultipleChoiceFilter(choices=APIKeyStatus.choices)
    scope = filters.CharFilter(method="filter_by_scope")
    is_usable = filters.BooleanFilter(method="filter_is_usable")
    expires_after = filters.IsoDateTimeFilter(field_name="expires_at", lookup_expr="gte")
    expires_before = filters.IsoDateTimeFilter(field_name="expires_at", lookup_expr="lte")
    last_used_after = filters.IsoDateTimeFilter(field_name="last_used_at", lookup_expr="gte")
    last_used_before = filters.IsoDateTimeFilter(field_name="last_used_at", lookup_expr="lte")
    ordering = filters.OrderingFilter(fields=(("created_at", "created_at"), ("expires_at", "expires_at"), ("last_used_at", "last_used_at")))

    class Meta:
        model = APIKey
        fields = ()

    def filter_by_scope(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(scopes__contains=[value])

    def filter_is_usable(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.active().alive()
        return queryset.exclude(status=APIKeyStatus.ACTIVE)