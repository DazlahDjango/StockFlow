from django_filters import rest_framework as filters

from apps.accounts.api.filters.base import BaseFilterSet, DateRangeFilterMixin, SoftDeleteFilterMixin
from apps.accounts.constants import LoginAttemptResult
from apps.accounts.models.login_attempt import LoginAttempt


class LoginAttemptFilter(DateRangeFilterMixin, SoftDeleteFilterMixin, BaseFilterSet):
    user = filters.UUIDFilter(field_name="user_id")
    email = filters.CharFilter(field_name="email", lookup_expr="iexact")
    email_contains = filters.CharFilter(field_name="email", lookup_expr="icontains")
    result = filters.MultipleChoiceFilter(choices=LoginAttemptResult.choices)
    only_failed = filters.BooleanFilter(method="filter_only_failed")
    ip_address = filters.CharFilter(field_name="ip_address")
    device_id = filters.CharFilter(field_name="device_id", lookup_expr="iexact")
    ordering = filters.OrderingFilter(fields=(("created_at", "created_at"),))

    class Meta:
        model = LoginAttempt
        fields = ()

    def filter_only_failed(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.failed()
        return queryset.successful()