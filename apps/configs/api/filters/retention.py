from __future__ import annotations

import django_filters as filters

from apps.configs.models import RetentionPolicy, RetentionRun
from apps.configs.api.filters.base import SoftDeleteFilterSet, ConfigsFilterSet


class RetentionPolicyFilter(SoftDeleteFilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    strategy = filters.CharFilter(field_name="strategy")
    backup_type = filters.CharFilter(field_name="backup_type")
    target_tenant_id = filters.CharFilter(field_name="target_tenant_id")
    is_enabled = filters.BooleanFilter(field_name="is_enabled")
    is_primary = filters.BooleanFilter(field_name="is_primary")
    is_legal_hold = filters.BooleanFilter(field_name="is_legal_hold")
    is_global = filters.BooleanFilter(method="filter_global")
    has_next_run = filters.BooleanFilter(method="filter_has_next_run")
    next_run_before = filters.IsoDateTimeFilter(field_name="next_run_at", lookup_expr="lte")
    minimum_retention_min = filters.NumberFilter(field_name="minimum_retention_days", lookup_expr="gte")

    class Meta:
        model = RetentionPolicy
        fields = ("strategy", "backup_type", "target_tenant_id", "is_enabled", "is_primary")

    def filter_global(self, queryset, name, value):
        if value:
            return queryset.filter(target_tenant_id="")
        return queryset.exclude(target_tenant_id="")

    def filter_has_next_run(self, queryset, name, value):
        if value:
            return queryset.filter(next_run_at__isnull=False)
        return queryset.filter(next_run_at__isnull=True)


class RetentionRunFilter(ConfigsFilterSet):
    policy = filters.NumberFilter(field_name="policy_id")
    status = filters.CharFilter(field_name="status")
    started_after = filters.IsoDateTimeFilter(field_name="started_at", lookup_expr="gte")
    started_before = filters.IsoDateTimeFilter(field_name="started_at", lookup_expr="lte")
    completed_after = filters.IsoDateTimeFilter(field_name="completed_at", lookup_expr="gte")
    completed_before = filters.IsoDateTimeFilter(field_name="completed_at", lookup_expr="lte")
    has_deletions = filters.BooleanFilter(method="filter_has_deletions")
    has_errors = filters.BooleanFilter(method="filter_has_errors")

    class Meta:
        model = RetentionRun
        fields = ("policy", "status")

    def filter_has_deletions(self, queryset, name, value):
        if value:
            return queryset.filter(deleted_count__gt=0)
        return queryset.filter(deleted_count=0)

    def filter_has_errors(self, queryset, name, value):
        if value:
            return queryset.filter(error_count__gt=0)
        return queryset.filter(error_count=0)