# apps/sales/api/filters/customer_contact.py

import django_filters

from apps.sales.constants import ContactType
from apps.sales.models import CustomerContact

__all__ = ["CustomerContactFilter"]


class CustomerContactFilter(django_filters.FilterSet):
    customer_id = django_filters.UUIDFilter(field_name="customer_id")
    contact_type = django_filters.CharFilter(method="filter_contact_type")
    email = django_filters.CharFilter(field_name="email", lookup_expr="iexact")
    phone = django_filters.CharFilter(field_name="phone", lookup_expr="exact")
    is_active = django_filters.BooleanFilter(field_name="is_active")
    is_primary = django_filters.BooleanFilter(field_name="is_primary")
    receives_notifications = django_filters.BooleanFilter(field_name="receives_notifications")
    search = django_filters.CharFilter(method="filter_search")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = CustomerContact
        fields = ("customer_id", "contact_type", "email", "phone", "is_active", "is_primary", "receives_notifications")

    def filter_contact_type(self, queryset, name, value):
        values = [v.strip() for v in (value or "").split(",") if v.strip()]
        if not values:
            return queryset
        if any(v not in ContactType.values for v in values):
            return queryset.none()
        return queryset.filter(contact_type__in=values)

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.search(value)