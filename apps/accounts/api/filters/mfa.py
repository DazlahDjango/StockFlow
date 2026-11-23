from django_filters import rest_framework as filters

from apps.accounts.api.filters.base import BaseFilterSet, DateRangeFilterMixin, SoftDeleteFilterMixin
from apps.accounts.constants import MFAType
from apps.accounts.models.mfa import MFADevice


class MFADeviceFilter(DateRangeFilterMixin, SoftDeleteFilterMixin, BaseFilterSet):
    user = filters.UUIDFilter(field_name="user_id")
    tenant = filters.UUIDFilter(field_name="tenant_id")
    mfa_type = filters.MultipleChoiceFilter(choices=MFAType.choices)
    is_primary = filters.BooleanFilter(field_name="is_primary")
    is_active = filters.BooleanFilter(field_name="is_active")
    confirmed = filters.BooleanFilter(method="filter_confirmed")
    used_after = filters.IsoDateTimeFilter(field_name="last_used_at", lookup_expr="gte")
    used_before = filters.IsoDateTimeFilter(field_name="last_used_at", lookup_expr="lte")
    ordering = filters.OrderingFilter(fields=(("created_at", "created_at"), ("last_used_at", "last_used_at")))

    class Meta:
        model = MFADevice
        fields = ()

    def filter_confirmed(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.confirmed()
        return queryset.unconfirmed()