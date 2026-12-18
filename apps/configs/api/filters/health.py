from __future__ import annotations

import django_filters as filters

from apps.configs.models import HealthCheckResult, HealthProbeDefinition
from apps.configs.api.filters.base import ConfigsFilterSet


class HealthProbeDefinitionFilter(ConfigsFilterSet):
    module = filters.NumberFilter(field_name="module_id")
    module_label = filters.CharFilter(field_name="module__app_label", lookup_expr="iexact")
    probe_type = filters.CharFilter(field_name="probe_type")
    is_enabled = filters.BooleanFilter(field_name="is_enabled")
    is_public_safe = filters.BooleanFilter(field_name="is_public_safe")
    interval_min = filters.NumberFilter(field_name="interval_seconds", lookup_expr="gte")
    interval_max = filters.NumberFilter(field_name="interval_seconds", lookup_expr="lte")
    next_run_before = filters.IsoDateTimeFilter(field_name="next_run_at", lookup_expr="lte")
    next_run_after = filters.IsoDateTimeFilter(field_name="next_run_at", lookup_expr="gte")

    class Meta:
        model = HealthProbeDefinition
        fields = ("module", "probe_type", "is_enabled", "is_public_safe")


class HealthCheckResultFilter(ConfigsFilterSet):
    module = filters.NumberFilter(field_name="module_id")
    module_label = filters.CharFilter(field_name="module__app_label", lookup_expr="iexact")
    probe_type = filters.CharFilter(field_name="probe_type")
    status = filters.CharFilter(field_name="status")
    statuses = filters.MultipleChoiceFilter(field_name="status", choices=(("healthy", "healthy"), ("degraded", "degraded"), ("unhealthy", "unhealthy"), ("unknown", "unknown")))
    state_changed = filters.BooleanFilter(field_name="state_changed")
    checked_after = filters.IsoDateTimeFilter(field_name="checked_at", lookup_expr="gte")
    checked_before = filters.IsoDateTimeFilter(field_name="checked_at", lookup_expr="lte")
    latency_min = filters.NumberFilter(field_name="latency_ms", lookup_expr="gte")
    latency_max = filters.NumberFilter(field_name="latency_ms", lookup_expr="lte")
    correlation_id = filters.CharFilter(field_name="correlation_id")
    checked_by = filters.CharFilter(field_name="checked_by", lookup_expr="iexact")

    class Meta:
        model = HealthCheckResult
        fields = ("module", "probe_type", "status", "state_changed", "correlation_id")