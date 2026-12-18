from __future__ import annotations

import django_filters as filters

from apps.configs.models import RecoveryPlan, RestoreJob, RestoreVerification
from apps.configs.api.filters.base import SoftDeleteFilterSet, ConfigsFilterSet


class RecoveryPlanFilter(SoftDeleteFilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    mode = filters.CharFilter(field_name="mode")
    target = filters.CharFilter(field_name="target")
    target_tenant_id = filters.CharFilter(field_name="target_tenant_id")
    is_enabled = filters.BooleanFilter(field_name="is_enabled")
    is_default = filters.BooleanFilter(field_name="is_default")
    is_primary = filters.BooleanFilter(field_name="is_primary")
    needs_drill = filters.BooleanFilter(method="filter_needs_drill")
    drilled_after = filters.IsoDateTimeFilter(field_name="last_drilled_at", lookup_expr="gte")
    drilled_before = filters.IsoDateTimeFilter(field_name="last_drilled_at", lookup_expr="lte")
    rto_max = filters.NumberFilter(field_name="rto_minutes", lookup_expr="lte")
    rpo_max = filters.NumberFilter(field_name="rpo_minutes", lookup_expr="lte")

    class Meta:
        model = RecoveryPlan
        fields = ("mode", "target", "target_tenant_id", "is_enabled", "is_default")

    def filter_needs_drill(self, queryset, name, value):
        from apps.configs.utils import compute_retention_cutoff
        from apps.configs.constants import ConfigDefaults

        cutoff = compute_retention_cutoff(unit="day", amount=ConfigDefaults.DR_DRILL_MAX_AGE_DAYS)
        if value:
            from django.db.models import Q

            return queryset.filter(Q(last_drilled_at__isnull=True) | Q(last_drilled_at__lt=cutoff))
        return queryset.filter(last_drilled_at__isnull=False, last_drilled_at__gte=cutoff)


class RestoreJobFilter(ConfigsFilterSet):
    plan = filters.NumberFilter(field_name="plan_id")
    mode = filters.CharFilter(field_name="mode")
    status = filters.CharFilter(field_name="status")
    statuses = filters.MultipleChoiceFilter(field_name="status", choices=(("planned", "planned"), ("preflight", "preflight"), ("running", "running"), ("verifying", "verifying"), ("succeeded", "succeeded"), ("failed", "failed"), ("rolled_back", "rolled_back"), ("cancelled", "cancelled")))
    source_backup = filters.NumberFilter(field_name="source_backup_id")
    target_tenant_id = filters.CharFilter(field_name="target_tenant_id")
    target = filters.CharFilter(field_name="target")
    promoted = filters.BooleanFilter(method="filter_promoted")
    has_error = filters.BooleanFilter(method="filter_has_error")
    started_after = filters.IsoDateTimeFilter(field_name="started_at", lookup_expr="gte")
    started_before = filters.IsoDateTimeFilter(field_name="started_at", lookup_expr="lte")
    completed_after = filters.IsoDateTimeFilter(field_name="completed_at", lookup_expr="gte")
    completed_before = filters.IsoDateTimeFilter(field_name="completed_at", lookup_expr="lte")
    promoted_after = filters.IsoDateTimeFilter(field_name="promoted_at", lookup_expr="gte")
    target_time_after = filters.IsoDateTimeFilter(field_name="target_time", lookup_expr="gte")
    target_time_before = filters.IsoDateTimeFilter(field_name="target_time", lookup_expr="lte")
    correlation_id = filters.CharFilter(field_name="correlation_id")

    class Meta:
        model = RestoreJob
        fields = ("plan", "mode", "status", "target_tenant_id", "target")

    def filter_promoted(self, queryset, name, value):
        if value:
            return queryset.filter(promoted_at__isnull=False)
        return queryset.filter(promoted_at__isnull=True)

    def filter_has_error(self, queryset, name, value):
        if value:
            return queryset.exclude(error_message="")
        return queryset.filter(error_message="")


class RestoreVerificationFilter(ConfigsFilterSet):
    restore_job = filters.NumberFilter(field_name="restore_job_id")
    check_name = filters.CharFilter(field_name="check_name", lookup_expr="icontains")
    check_type = filters.CharFilter(field_name="check_type")
    passed = filters.BooleanFilter(field_name="passed")

    class Meta:
        model = RestoreVerification
        fields = ("restore_job", "check_name", "check_type", "passed")