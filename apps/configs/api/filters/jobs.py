from __future__ import annotations

import django_filters as filters

from apps.configs.models import PlatformJob
from apps.configs.api.filters.base import ConfigsFilterSet


class PlatformJobFilter(ConfigsFilterSet):
    job_type = filters.CharFilter(field_name="job_type")
    status = filters.CharFilter(field_name="status")
    statuses = filters.MultipleChoiceFilter(field_name="status", choices=(("queued", "queued"), ("running", "running"), ("succeeded", "succeeded"), ("failed", "failed"), ("retrying", "retrying"), ("cancelled", "cancelled"), ("dead_letter", "dead_letter"), ("timed_out", "timed_out")))
    priority = filters.CharFilter(field_name="priority")
    queue_name = filters.CharFilter(field_name="queue_name", lookup_expr="iexact")
    worker_id = filters.CharFilter(field_name="worker_id", lookup_expr="iexact")
    parent_job = filters.NumberFilter(field_name="parent_job_id")
    root_jobs = filters.BooleanFilter(method="filter_root_jobs")
    target_type = filters.CharFilter(field_name="target_type")
    target_id = filters.CharFilter(field_name="target_id")
    module_id = filters.NumberFilter(field_name="module_id")
    idempotency_key = filters.CharFilter(field_name="idempotency_key", lookup_expr="iexact")
    correlation_id = filters.CharFilter(field_name="correlation_id")
    in_flight = filters.BooleanFilter(method="filter_in_flight")
    terminal = filters.BooleanFilter(method="filter_terminal")
    can_retry = filters.BooleanFilter(method="filter_can_retry")
    overdue = filters.BooleanFilter(method="filter_overdue")
    scheduled_after = filters.IsoDateTimeFilter(field_name="scheduled_at", lookup_expr="gte")
    scheduled_before = filters.IsoDateTimeFilter(field_name="scheduled_at", lookup_expr="lte")
    started_after = filters.IsoDateTimeFilter(field_name="started_at", lookup_expr="gte")
    started_before = filters.IsoDateTimeFilter(field_name="started_at", lookup_expr="lte")
    completed_after = filters.IsoDateTimeFilter(field_name="completed_at", lookup_expr="gte")
    completed_before = filters.IsoDateTimeFilter(field_name="completed_at", lookup_expr="lte")
    retry_count_min = filters.NumberFilter(field_name="retry_count", lookup_expr="gte")
    has_progress = filters.BooleanFilter(method="filter_has_progress")
    created_by = filters.CharFilter(field_name="created_by", lookup_expr="iexact")

    class Meta:
        model = PlatformJob
        fields = ("job_type", "status", "priority", "queue_name", "target_type", "target_id", "module_id")

    def filter_root_jobs(self, queryset, name, value):
        if value:
            return queryset.filter(parent_job__isnull=True)
        return queryset.filter(parent_job__isnull=False)

    def filter_in_flight(self, queryset, name, value):
        if value:
            return queryset.filter(status__in=("queued", "running", "retrying"))
        return queryset.exclude(status__in=("queued", "running", "retrying"))

    def filter_terminal(self, queryset, name, value):
        if value:
            return queryset.filter(status__in=("succeeded", "failed", "cancelled", "dead_letter", "timed_out"))
        return queryset.exclude(status__in=("succeeded", "failed", "cancelled", "dead_letter", "timed_out"))

    def filter_can_retry(self, queryset, name, value):
        if value:
            return queryset.filter(status__in=("failed", "timed_out"))
        return queryset.exclude(status__in=("failed", "timed_out"))

    def filter_overdue(self, queryset, name, value):
        from apps.configs.utils import now

        reference = now()
        if value:
            return queryset.filter(status__in=("queued", "running", "retrying"), timeout_at__isnull=False, timeout_at__lt=reference)
        return queryset.exclude(status__in=("queued", "running", "retrying"), timeout_at__isnull=False, timeout_at__lt=reference)

    def filter_has_progress(self, queryset, name, value):
        if value:
            return queryset.filter(progress_percent__isnull=False)
        return queryset.filter(progress_percent__isnull=True)