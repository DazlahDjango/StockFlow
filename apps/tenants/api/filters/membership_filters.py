import django_filters

from apps.common.constants import UserRole
from apps.tenants.constants import MembershipStatus
from apps.tenants.models import TenantMembership


class MembershipFilter(django_filters.FilterSet):
    role = django_filters.ChoiceFilter(choices=UserRole.choices)
    status = django_filters.ChoiceFilter(choices=MembershipStatus.choices)
    is_active = django_filters.BooleanFilter()
    user_email = django_filters.CharFilter(field_name="user__email", lookup_expr="iexact")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = TenantMembership
        fields = ("role", "status", "is_active", "user_email", "created_after", "created_before")