import django_filters

from apps.tenants.constants import TenantStatus
from apps.tenants.models import Tenant


class TenantFilter(django_filters.FilterSet):
    status = django_filters.ChoiceFilter(choices=TenantStatus.choices)
    slug = django_filters.CharFilter(lookup_expr="iexact")
    name = django_filters.CharFilter(lookup_expr="icontains")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    is_archived = django_filters.BooleanFilter(method="filter_is_archived")

    class Meta:
        model = Tenant
        fields = ("status", "slug", "name", "created_after", "created_before", "is_archived")

    def filter_is_archived(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.filter(status=TenantStatus.ARCHIVED)
        return queryset.exclude(status=TenantStatus.ARCHIVED)