from django.db.models import Q
from django_filters import rest_framework as filters

from apps.accounts.api.filters.base import BaseFilterSet, DateRangeFilterMixin, SearchFilterMixin, SoftDeleteFilterMixin
from apps.accounts.models.profile import UserProfile


class UserProfileFilter(SearchFilterMixin, DateRangeFilterMixin, SoftDeleteFilterMixin, BaseFilterSet):
    user = filters.UUIDFilter(field_name="user_id")
    display_name = filters.CharFilter(field_name="display_name", lookup_expr="icontains")
    job_title = filters.CharFilter(field_name="job_title", lookup_expr="icontains")
    department = filters.CharFilter(field_name="department", lookup_expr="iexact")
    company_name = filters.CharFilter(field_name="company_name", lookup_expr="icontains")
    country = filters.CharFilter(field_name="country", lookup_expr="iexact")
    city = filters.CharFilter(field_name="city", lookup_expr="icontains")
    has_avatar = filters.BooleanFilter(method="filter_has_avatar")
    ordering = filters.OrderingFilter(fields=(("created_at", "created_at"), ("updated_at", "updated_at"), ("display_name", "display_name")))

    class Meta:
        model = UserProfile
        fields = ()

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        term = value.strip()
        return queryset.filter(Q(display_name__icontains=term) | Q(job_title__icontains=term) | Q(department__icontains=term) | Q(company_name__icontains=term) | Q(user__email__icontains=term))

    def filter_has_avatar(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.exclude(avatar_url="")
        return queryset.filter(avatar_url="")