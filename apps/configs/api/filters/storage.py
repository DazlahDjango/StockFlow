from __future__ import annotations

import django_filters as filters

from apps.configs.models import StorageBackend, StorageBackendHealth
from apps.configs.api.filters.base import SoftDeleteFilterSet, ConfigsFilterSet


class StorageBackendFilter(SoftDeleteFilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    backend_type = filters.CharFilter(field_name="backend_type")
    status = filters.CharFilter(field_name="status")
    is_enabled = filters.BooleanFilter(field_name="is_enabled")
    is_primary = filters.BooleanFilter(field_name="is_primary")
    priority_min = filters.NumberFilter(field_name="priority", lookup_expr="gte")
    priority_max = filters.NumberFilter(field_name="priority", lookup_expr="lte")
    has_credentials = filters.BooleanFilter(method="filter_has_credentials")
    has_failures = filters.BooleanFilter(method="filter_has_failures")
    region = filters.CharFilter(field_name="region", lookup_expr="iexact")

    class Meta:
        model = StorageBackend
        fields = ("backend_type", "status", "is_enabled", "is_primary")

    def filter_has_credentials(self, queryset, name, value):
        if value:
            return queryset.exclude(encrypted_credentials="")
        return queryset.filter(encrypted_credentials="")

    def filter_has_failures(self, queryset, name, value):
        if value:
            return queryset.filter(consecutive_failures__gt=0)
        return queryset.filter(consecutive_failures=0)


class StorageBackendHealthFilter(ConfigsFilterSet):
    storage_backend = filters.NumberFilter(field_name="storage_backend_id")
    status = filters.CharFilter(field_name="status")
    state_changed = filters.BooleanFilter(field_name="state_changed")
    checked_after = filters.IsoDateTimeFilter(field_name="checked_at", lookup_expr="gte")
    checked_before = filters.IsoDateTimeFilter(field_name="checked_at", lookup_expr="lte")

    class Meta:
        model = StorageBackendHealth
        fields = ("storage_backend", "status", "state_changed")