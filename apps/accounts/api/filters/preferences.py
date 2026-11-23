from django_filters import rest_framework as filters

from apps.accounts.api.filters.base import BaseFilterSet, DateRangeFilterMixin, SoftDeleteFilterMixin
from apps.accounts.models.preferences import UserPreferences


class UserPreferencesFilter(DateRangeFilterMixin, SoftDeleteFilterMixin, BaseFilterSet):
    user = filters.UUIDFilter(field_name="user_id")
    language = filters.CharFilter(field_name="language", lookup_expr="iexact")
    timezone = filters.CharFilter(field_name="timezone", lookup_expr="iexact")
    theme = filters.CharFilter(field_name="theme", lookup_expr="iexact")
    digest_frequency = filters.CharFilter(field_name="digest_frequency", lookup_expr="iexact")
    security_alerts = filters.BooleanFilter(field_name="security_alerts")
    marketing_opt_in = filters.BooleanFilter(field_name="marketing_opt_in")
    channel = filters.CharFilter(method="filter_by_channel")
    category = filters.CharFilter(method="filter_by_category")
    ordering = filters.OrderingFilter(fields=(("created_at", "created_at"), ("updated_at", "updated_at")))

    class Meta:
        model = UserPreferences
        fields = ()

    def filter_by_channel(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(enabled_channels__contains=[value])

    def filter_by_category(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(enabled_categories__contains=[value])