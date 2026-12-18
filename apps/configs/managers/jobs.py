from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.constants import JobStatus
from apps.configs.managers.base import JobManagerBase
from apps.configs.querysets.jobs import PlatformJobQuerySet


class PlatformJobManager(JobManagerBase):
    def get_queryset(self) -> PlatformJobQuerySet:
        return PlatformJobQuerySet(self.model, using=self._db)

    def by_job_type(self, job_type: str) -> PlatformJobQuerySet:
        return self.get_queryset().by_job_type(job_type)

    def backup_type_jobs(self) -> PlatformJobQuerySet:
        return self.get_queryset().backup_type_jobs()

    def recovery_jobs(self) -> PlatformJobQuerySet:
        return self.get_queryset().recovery_jobs()

    def key_rotation_jobs(self) -> PlatformJobQuerySet:
        return self.get_queryset().key_rotation_jobs()

    def health_check_jobs(self) -> PlatformJobQuerySet:
        return self.get_queryset().health_check_jobs()

    def risk_scan_jobs(self) -> PlatformJobQuerySet:
        return self.get_queryset().risk_scan_jobs()

    def db_maintenance_jobs(self) -> PlatformJobQuerySet:
        return self.get_queryset().db_maintenance_jobs()

    def migration_jobs(self) -> PlatformJobQuerySet:
        return self.get_queryset().migration_jobs()

    def drift_scan_jobs(self) -> PlatformJobQuerySet:
        return self.get_queryset().drift_scan_jobs()

    def audit_verify_jobs(self) -> PlatformJobQuerySet:
        return self.get_queryset().audit_verify_jobs()

    def by_parent_job(self, parent_job_id: int) -> PlatformJobQuerySet:
        return self.get_queryset().by_parent_job(parent_job_id)

    def root_jobs(self) -> PlatformJobQuerySet:
        return self.get_queryset().root_jobs()

    def for_target(self, target_type: str, target_id: str) -> PlatformJobQuerySet:
        return self.get_queryset().for_target(target_type, target_id)

    def by_module(self, module_id: int) -> PlatformJobQuerySet:
        return self.get_queryset().by_module(module_id)

    def by_queue(self, queue_name: str) -> PlatformJobQuerySet:
        return self.get_queryset().by_queue(queue_name)

    def by_worker(self, worker_id: str) -> PlatformJobQuerySet:
        return self.get_queryset().by_worker(worker_id)

    def retry_exhausted(self) -> PlatformJobQuerySet:
        return self.get_queryset().retry_exhausted()

    def can_retry(self) -> PlatformJobQuerySet:
        return self.get_queryset().can_retry()

    def by_idempotency_key(self, key: str) -> PlatformJobQuerySet:
        return self.get_queryset().by_idempotency_key(key)

    def with_idempotency_key(self) -> PlatformJobQuerySet:
        return self.get_queryset().with_idempotency_key()

    def without_idempotency_key(self) -> PlatformJobQuerySet:
        return self.get_queryset().without_idempotency_key()

    def started_since(self, moment: Any) -> PlatformJobQuerySet:
        return self.get_queryset().started_since(moment)

    def completed_since(self, moment: Any) -> PlatformJobQuerySet:
        return self.get_queryset().completed_since(moment)

    def scheduled_between(self, start: Any, end: Any) -> PlatformJobQuerySet:
        return self.get_queryset().scheduled_between(start, end)

    def with_progress(self) -> PlatformJobQuerySet:
        return self.get_queryset().with_progress()

    def completed_progress(self) -> PlatformJobQuerySet:
        return self.get_queryset().completed_progress()

    def ordered_for_worker(self) -> PlatformJobQuerySet:
        return self.get_queryset().ordered_for_worker()

    def ordered_newest(self) -> PlatformJobQuerySet:
        return self.get_queryset().ordered_newest()

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def latest_for_type(self, job_type: str) -> Any:
        return self.get_queryset().latest_for_type(job_type)

    def latest_for_idempotency_key(self, key: str) -> Any:
        return self.get_queryset().latest_for_idempotency_key(key)

    def failure_rate_since(self, moment: Any) -> float:
        return self.get_queryset().failure_rate_since(moment)

    def average_duration_seconds_since(self, moment: Any) -> float:
        return self.get_queryset().average_duration_seconds_since(moment)

    def enqueue(self, *, job_type: str, defaults: dict[str, Any] | None = None) -> Any:
        payload = {"job_type": job_type, "status": JobStatus.QUEUED.value}
        if defaults:
            payload.update(defaults)
        return self.create(**payload)

    def enqueue_idempotent(self, *, job_type: str, idempotency_key: str, defaults: dict[str, Any] | None = None) -> tuple[Any, bool]:
        existing = self.latest_for_idempotency_key(idempotency_key)
        if existing is not None:
            return existing, False
        payload = {"job_type": job_type, "idempotency_key": idempotency_key, "status": JobStatus.QUEUED.value}
        if defaults:
            payload.update(defaults)
        return self.create(**payload), True

    def mark_running(self, job_id: int, *, worker_id: str = "", started_at: Any = None) -> int:
        payload = {"status": JobStatus.RUNNING.value, "started_at": started_at or timezone.now(), "heartbeat_at": timezone.now()}
        if worker_id:
            payload["worker_id"] = worker_id
        return self.filter(id=job_id).update(**payload)

    def heartbeat(self, job_id: int, *, progress_percent: int | None = None) -> int:
        payload = {"heartbeat_at": timezone.now()}
        if progress_percent is not None:
            payload["progress_percent"] = max(0, min(100, progress_percent))
        return self.filter(id=job_id).update(**payload)

    def mark_succeeded(self, job_id: int, *, result: dict[str, Any] | None = None) -> int:
        from apps.configs.utils import safe_json_dumps

        payload = {"status": JobStatus.SUCCEEDED.value, "completed_at": timezone.now(), "progress_percent": 100}
        if result is not None:
            payload["result_json"] = safe_json_dumps(result)
        return self.filter(id=job_id).update(**payload)

    def mark_failed(self, job_id: int, *, error: str) -> int:
        return self.filter(id=job_id).update(status=JobStatus.FAILED.value, completed_at=timezone.now(), error_message=error)

    def mark_retrying(self, job_id: int, *, next_retry_at: Any, error: str = "") -> int:
        job = self.filter(id=job_id).first()
        retry_count = (getattr(job, "retry_count", 0) or 0) + 1
        payload = {"status": JobStatus.RETRYING.value, "retry_count": retry_count, "next_retry_at": next_retry_at}
        if error:
            payload["error_message"] = error
        return self.filter(id=job_id).update(**payload)

    def mark_cancelled(self, job_id: int, *, reason: str = "") -> int:
        return self.filter(id=job_id).update(status=JobStatus.CANCELLED.value, completed_at=timezone.now(), error_message=reason)

    def mark_dead_letter(self, job_id: int, *, reason: str = "") -> int:
        return self.filter(id=job_id).update(status=JobStatus.DEAD_LETTER.value, completed_at=timezone.now(), error_message=reason)

    def mark_timed_out(self, job_id: int) -> int:
        return self.filter(id=job_id).update(status=JobStatus.TIMED_OUT.value, completed_at=timezone.now())

    def requeue_retries(self, moment: Any = None) -> int:
        due = self.due_for_retry(moment=moment)
        return due.update(status=JobStatus.QUEUED.value, next_retry_at=None)

    def timeout_overdue(self, moment: Any = None) -> int:
        return self.overdue(moment=moment).update(status=JobStatus.TIMED_OUT.value, completed_at=timezone.now())

    def cancel_stale_heartbeat(self, *, threshold_seconds: int = 300) -> int:
        return self.with_stale_heartbeat(threshold_seconds=threshold_seconds).update(status=JobStatus.TIMED_OUT.value, completed_at=timezone.now())

    def queue_depth(self) -> int:
        return self.queued().count()

    def queue_depth_by_type(self) -> dict[str, int]:
        from django.db.models import Count

        return dict(self.queued().values_list("job_type").annotate(total=Count("id")))

    def dead_letter_count_since(self, moment: Any) -> int:
        return self.created_since(moment).dead_letter().count()