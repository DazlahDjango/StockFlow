from __future__ import annotations

import django_filters as filters

from apps.configs.models import MaintenanceOperation, MaintenanceWindow, PlatformLock
from apps.configs.api.filters.base import ConfigsFilterSet


class MaintenanceWindowFilter(ConfigsFilterSet):
    scope = filters.CharFilter(field_name="scope")
    module = filters.NumberFilter(field_name="module_id")
    status = filters.CharFilter(field_name="status")
    statuses = filters.MultipleChoiceFilter(field_name="status", choices=(("scheduled", "scheduled"), ("active", "active"), ("completed", "completed"), ("cancelled", "cancelled")))
    starts_after = filters.IsoDateTimeFilter(field_name="starts_at", lookup_expr="gte")
    starts_before = filters.IsoDateTimeFilter(field_name="starts_at", lookup_expr="lte")
    ends_after = filters.IsoDateTimeFilter(field_name="ends_at", lookup_expr="gte")
    ends_before = filters.IsoDateTimeFilter(field_name="ends_at", lookup_expr="lte")
    current = filters.BooleanFilter(method="filter_current")

    class Meta:
        model = MaintenanceWindow
        fields = ("scope", "module", "status")

    def filter_current(self, queryset, name, value):
        from apps.configs.utils import now

        reference = now()
        if value:
            return queryset.filter(status="active", starts_at__lte=reference, ends_at__gte=reference)
        return queryset.exclude(status="active", starts_at__lte=reference, ends_at__gte=reference)


class MaintenanceOperationFilter(ConfigsFilterSet):
    window = filters.NumberFilter(field_name="window_id")
    scope = filters.CharFilter(field_name="scope")
    module = filters.NumberFilter(field_name="module_id")
    operation_type = filters.CharFilter(field_name="operation_type")
    status = filters.CharFilter(field_name="status")
    in_flight = filters.BooleanFilter(method="filter_in_flight")
    overdue = filters.BooleanFilter(method="filter_overdue")

    class Meta:
        model = MaintenanceOperation
        fields = ("window", "scope", "module", "operation_type", "status")

    def filter_in_flight(self, queryset, name, value):
        if value:
            return queryset.filter(status__in=("queued", "running"))
        return queryset.exclude(status__in=("queued", "running"))

    def filter_overdue(self, queryset, name, value):
        from apps.configs.utils import now

        reference = now()
        if value:
            return queryset.filter(status__in=("queued", "running"), timeout_at__isnull=False, timeout_at__lt=reference)
        return queryset.exclude(status__in=("queued", "running"), timeout_at__isnull=False, timeout_at__lt=reference)


class PlatformLockFilter(ConfigsFilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    scope = filters.CharFilter(field_name="scope")
    module = filters.NumberFilter(field_name="module_id")
    holder = filters.CharFilter(field_name="holder", lookup_expr="icontains")
    is_held = filters.BooleanFilter(field_name="is_held")
    active = filters.BooleanFilter(method="filter_active")
    expired = filters.BooleanFilter(method="filter_expired")

    class Meta:
        model = PlatformLock
        fields = ("scope", "module", "is_held")

    def filter_active(self, queryset, name, value):
        from apps.configs.utils import now

        reference = now()
        if value:
            return queryset.filter(is_held=True, expires_at__gte=reference)
        return queryset.exclude(is_held=True, expires_at__gte=reference)

    def filter_expired(self, queryset, name, value):
        from apps.configs.utils import now

        reference = now()
        if value:
            return queryset.filter(is_held=True, expires_at__lt=reference)
        return queryset.exclude(is_held=True, expires_at__lt=reference)