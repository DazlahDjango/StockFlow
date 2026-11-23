from django.db.models import Q
from django_filters import rest_framework as filters

from apps.accounts.api.filters.base import BaseFilterSet, DateRangeFilterMixin, SearchFilterMixin, SoftDeleteFilterMixin
from apps.accounts.constants import Gender, UserStatus, UserType
from apps.accounts.models.user import User


class UserFilter(SearchFilterMixin, DateRangeFilterMixin, SoftDeleteFilterMixin, BaseFilterSet):
    email = filters.CharFilter(field_name="email", lookup_expr="iexact")
    email_contains = filters.CharFilter(field_name="email", lookup_expr="icontains")
    username = filters.CharFilter(field_name="username", lookup_expr="iexact")
    username_contains = filters.CharFilter(field_name="username", lookup_expr="icontains")
    first_name = filters.CharFilter(field_name="first_name", lookup_expr="icontains")
    last_name = filters.CharFilter(field_name="last_name", lookup_expr="icontains")
    phone_number = filters.CharFilter(field_name="phone_number", lookup_expr="iexact")
    status = filters.MultipleChoiceFilter(choices=UserStatus.choices)
    user_type = filters.MultipleChoiceFilter(choices=UserType.choices)
    gender = filters.ChoiceFilter(choices=Gender.choices)
    is_active = filters.BooleanFilter(field_name="is_active")
    is_email_verified = filters.BooleanFilter(field_name="is_email_verified")
    is_phone_verified = filters.BooleanFilter(field_name="is_phone_verified")
    is_mfa_enabled = filters.BooleanFilter(field_name="is_mfa_enabled")
    is_staff = filters.BooleanFilter(field_name="is_staff")
    is_superuser = filters.BooleanFilter(field_name="is_superuser")
    is_locked = filters.BooleanFilter(method="filter_is_locked")
    tenant = filters.UUIDFilter(method="filter_by_tenant")
    has_profile = filters.BooleanFilter(method="filter_has_profile")
    ordering = filters.OrderingFilter(fields=(("created_at", "created_at"), ("updated_at", "updated_at"), ("email", "email"), ("username", "username"), ("last_login_at", "last_login_at")))

    class Meta:
        model = User
        fields = ()

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        term = value.strip()
        return queryset.filter(Q(email__icontains=term) | Q(username__icontains=term) | Q(first_name__icontains=term) | Q(last_name__icontains=term) | Q(phone_number__icontains=term))

    def filter_is_locked(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.locked()
        return queryset.unlocked()

    def filter_by_tenant(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.for_tenant_id(value)

    def filter_has_profile(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.filter(profile__isnull=False)
        return queryset.filter(profile__isnull=True)