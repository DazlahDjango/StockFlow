from django_filters import rest_framework as filters

from apps.accounts.api.filters.base import BaseFilterSet, DateRangeFilterMixin, SoftDeleteFilterMixin
from apps.accounts.constants import PasswordResetStatus
from apps.accounts.models.password_reset import PasswordReset


class PasswordResetFilter(DateRangeFilterMixin, SoftDeleteFilterMixin, BaseFilterSet):
    user = filters.UUIDFilter(field_name="user_id")
    email = filters.CharFilter(field_name="email", lookup_expr="iexact")
    status = filters.MultipleChoiceFilter(choices=PasswordResetStatus.choices)
    expires_after = filters.IsoDateTimeFilter(field_name="expires_at", lookup_expr="gte")
    expires_before = filters.IsoDateTimeFilter(field_name="expires_at", lookup_expr="lte")
    used_after = filters.IsoDateTimeFilter(field_name="used_at", lookup_expr="gte")
    used_before = filters.IsoDateTimeFilter(field_name="used_at", lookup_expr="lte")
    is_usable = filters.BooleanFilter(method="filter_is_usable")
    ordering = filters.OrderingFilter(fields=(("created_at", "created_at"), ("expires_at", "expires_at")))

    class Meta:
        model = PasswordReset
        fields = ()

    def filter_is_usable(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.usable()
        return queryset.exclude(status=PasswordResetStatus.PENDING)