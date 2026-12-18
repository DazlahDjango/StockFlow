from __future__ import annotations

from typing import Any

from django.db.models import F

from apps.configs.constants import JobStatus
from apps.configs.querysets.base import JobQuerySet


class PlatformJobQuerySet(JobQuerySet):
    def by_job_type(self, job_type: str) -> "PlatformJobQuerySet":
        return self.by_type(job_type)

    def backup_type_jobs(self) -> "PlatformJobQuerySet":
        return self.by_type("backup")

    def recovery_jobs(self) -> "PlatformJobQuerySet":
        return self.by_type("recovery")

    def key_rotation_jobs(self) -> "PlatformJobQuerySet":
        return self.by_type("key_rotation")

    def health_check_jobs(self) -> "PlatformJobQuerySet":
        return self.by_type("health_check")

    def risk_scan_jobs(self) -> "PlatformJobQuerySet":
        return self.by_type("risk_scan")

    def db_maintenance_jobs(self) -> "PlatformJobQuerySet":
        return self.by_type("db_maintenance")

    def migration_jobs(self) -> "PlatformJobQuerySet":
        return self.by_type("migration")

    def drift_scan_jobs(self) -> "PlatformJobQuerySet":
        return self.by_type("drift_scan")

    def audit_verify_jobs(self) -> "PlatformJobQuerySet":
        return self.by_type("audit_verify")

    def by_parent_job(self, parent_job_id: int) -> "PlatformJobQuerySet":
        return self.filter(parent_job_id=parent_job_id)

    def root_jobs(self) -> "PlatformJobQuerySet":
        return self.filter(parent_job_id__isnull=True)

    def for_target(self, target_type: str, target_id: str) -> "PlatformJobQuerySet":
        return self.filter(target_type=target_type, target_id=str(target_id))

    def by_module(self, module_id: int) -> "PlatformJobQuerySet":
        return self.filter(module_id=module_id)

    def by_queue(self, queue_name: str) -> "PlatformJobQuerySet":
        if not queue_name:
            return self.none()
        return self.filter(queue_name=queue_name)

    def by_worker(self, worker_id: str) -> "PlatformJobQuerySet":
        if not worker_id:
            return self.none()
        return self.filter(worker_id=worker_id)

    def retry_exhausted(self) -> "PlatformJobQuerySet":
        return self.filter(retry_count__gte=self.model.MAX_RETRIES) if hasattr(self.model, "MAX_RETRIES") else self.filter(status=JobStatus.DEAD_LETTER.value)

    def can_retry(self) -> "PlatformJobQuerySet":
        return self.filter(status__in=(JobStatus.FAILED.value, JobStatus.TIMED_OUT.value))

    def by_idempotency_key(self, key: str) -> "PlatformJobQuerySet":
        if not key:
            return self.none()
        return self.filter(idempotency_key=key)

    def with_idempotency_key(self) -> "PlatformJobQuerySet":
        return self.exclude(idempotency_key="")

    def without_idempotency_key(self) -> "PlatformJobQuerySet":
        return self.filter(idempotency_key="")

    def started_since(self, moment: Any) -> "PlatformJobQuerySet":
        return self.filter(started_at__gte=moment)

    def completed_since(self, moment: Any) -> "PlatformJobQuerySet":
        return self.filter(completed_at__gte=moment)

    def scheduled_between(self, start: Any, end: Any) -> "PlatformJobQuerySet":
        return self.filter(scheduled_at__gte=start, scheduled_at__lte=end)

    def with_progress(self) -> "PlatformJobQuerySet":
        return self.exclude(progress_percent__isnull=True)

    def completed_progress(self) -> "PlatformJobQuerySet":
        return self.filter(progress_percent=100)

    def ordered_for_worker(self) -> "PlatformJobQuerySet":
        return self.due().order_by("-priority_rank", F("scheduled_at").asc(nulls_first=True), "created_at", "id")

    def ordered_newest(self) -> "PlatformJobQuerySet":
        return self.order_by("-created_at", "-id")

    def latest(self) -> Any:
        return self.order_by("-created_at", "-id").first()

    def latest_for_type(self, job_type: str) -> Any:
        return self.by_type(job_type).order_by("-created_at", "-id").first()

    def latest_for_idempotency_key(self, key: str) -> Any:
        return self.by_idempotency_key(key).order_by("-created_at", "-id").first()

    def failure_rate_since(self, moment: Any) -> float:
        total = self.filter(created_at__gte=moment).count()
        if total == 0:
            return 0.0
        failed = self.filter(created_at__gte=moment, status__in=(JobStatus.FAILED.value, JobStatus.DEAD_LETTER.value, JobStatus.TIMED_OUT.value)).count()
        return failed / total

    def average_duration_seconds_since(self, moment: Any) -> float:
        from django.db.models import Avg
        from django.db.models.functions import Extract

        durations = self.filter(created_at__gte=moment, started_at__isnull=False, completed_at__isnull=False).annotate(duration=Extract("completed_at", "epoch") - Extract("started_at", "epoch")).aggregate(avg=Avg("duration"))
        return float(durations.get("avg") or 0.0)