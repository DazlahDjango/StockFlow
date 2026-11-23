from django_filters import rest_framework as filters

from apps.accounts.api.filters.base import BaseFilterSet, DateRangeFilterMixin, SoftDeleteFilterMixin
from apps.accounts.constants import SessionRevokeReason, SessionStatus
from apps.accounts.models.session import Session


class SessionFilter(DateRangeFilterMixin, SoftDeleteFilterMixin, BaseFilterSet):
    user = filters.UUIDFilter(field_name="user_id")
    tenant = filters.UUIDFilter(field_name="tenant_id")
    status = filters.MultipleChoiceFilter(choices=SessionStatus.choices)
    revoke_reason = filters.MultipleChoiceFilter(choices=SessionRevokeReason.choices)
    device_id = filters.CharFilter(field_name="device_id", lookup_expr="iexact")
    device_type = filters.CharFilter(field_name="device_type", lookup_expr="iexact")
    ip_address = filters.CharFilter(field_name="ip_address")
    is_active = filters.BooleanFilter(method="filter_is_active")
    expires_after = filters.IsoDateTimeFilter(field_name="expires_at", lookup_expr="gte")
    expires_before = filters.IsoDateTimeFilter(field_name="expires_at", lookup_expr="lte")
    issued_after = filters.IsoDateTimeFilter(field_name="issued_at", lookup_expr="gte")
    issued_before = filters.IsoDateTimeFilter(field_name="issued_at", lookup_expr="lte")
    ordering = filters.OrderingFilter(fields=(("issued_at", "issued_at"), ("expires_at", "expires_at"), ("last_activity_at", "last_activity_at")))

    class Meta:
        model = Session
        fields = ()

    def filter_is_active(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.active()
        return queryset.exclude(status=SessionStatus.ACTIVE)