from __future__ import annotations

import django_filters as filters

from apps.configs.models import DatabaseInspectionSnapshot, DatabaseOperation
from apps.configs.api.filters.base import ConfigsFilterSet


class DatabaseOperationFilter(ConfigsFilterSet):
    operation_type = filters.CharFilter(field_name="operation_type")
    status = filters.CharFilter(field_name="status")
    is_destructive = filters.BooleanFilter(field_name="is_destructive")
    in_flight = filters.BooleanFilter(method="filter_in_flight")
    has_pre_backup = filters.BooleanFilter(method="filter_has_pre_backup")
    started_after = filters.IsoDateTimeFilter(field_name="started_at", lookup_expr="gte")
    started_before = filters.IsoDateTimeFilter(field_name="started_at", lookup_expr="lte")
    completed_after = filters.IsoDateTimeFilter(field_name="completed_at", lookup_expr="gte")
    completed_before = filters.IsoDateTimeFilter(field_name="completed_at", lookup_expr="lte")
    created_by = filters.CharFilter(field_name="created_by", lookup_expr="iexact")
    correlation_id = filters.CharFilter(field_name="correlation_id")

    class Meta:
        model = DatabaseOperation
        fields = ("operation_type", "status", "is_destructive")

    def filter_in_flight(self, queryset, name, value):
        if value:
            return queryset.filter(status__in=("queued", "running"))
        return queryset.exclude(status__in=("queued", "running"))

    def filter_has_pre_backup(self, queryset, name, value):
        if value:
            return queryset.filter(pre_operation_backup__isnull=False)
        return queryset.filter(pre_operation_backup__isnull=True)


class DatabaseInspectionSnapshotFilter(ConfigsFilterSet):
    snapshot_type = filters.CharFilter(field_name="snapshot_type")
    captured_by = filters.CharFilter(field_name="captured_by", lookup_expr="iexact")
    captured_after = filters.IsoDateTimeFilter(field_name="captured_at", lookup_expr="gte")
    captured_before = filters.IsoDateTimeFilter(field_name="captured_at", lookup_expr="lte")
    size_min = filters.NumberFilter(field_name="size_bytes", lookup_expr="gte")
    size_max = filters.NumberFilter(field_name="size_bytes", lookup_expr="lte")

    class Meta:
        model = DatabaseInspectionSnapshot
        fields = ("snapshot_type", "captured_by")