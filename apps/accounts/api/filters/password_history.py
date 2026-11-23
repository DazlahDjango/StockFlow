from django_filters import rest_framework as filters

from apps.accounts.api.filters.base import BaseFilterSet, DateRangeFilterMixin, SoftDeleteFilterMixin
from apps.accounts.models.password_history import PasswordHistory


class PasswordHistoryFilter(DateRangeFilterMixin, SoftDeleteFilterMixin, BaseFilterSet):
    user = filters.UUIDFilter(field_name="user_id")
    change_reason = filters.CharFilter(field_name="change_reason", lookup_expr="iexact")
    changed_by = filters.UUIDFilter(field_name="changed_by_id")
    ordering = filters.OrderingFilter(fields=(("created_at", "created_at"),))

    class Meta:
        model = PasswordHistory
        fields = ()