from __future__ import annotations

from typing import Any, Callable

from django.db import transaction
from django.utils import timezone

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, ConfigDefaults, JobPriority, JobStatus, JobType
from apps.configs.exceptions import JobError, JobIdempotencyConflictError, JobNotFoundError, JobRetryExhaustedError, JobStateError, JobTimeoutError
from apps.configs.managers.jobs import PlatformJobManager
from apps.configs.services.audit import emit_failure, emit_success, emit_system_event
from apps.configs.utils import compute_backoff_seconds, generate_correlation_id, now, sanitize_error_message, should_retry_job


TERMINAL_STATUSES: frozenset[str] = frozenset({JobStatus.SUCCEEDED.value, JobStatus.FAILED.value, JobStatus.CANCELLED.value, JobStatus.DEAD_LETTER.value, JobStatus.TIMED_OUT.value})
IN_FLIGHT_STATUSES: frozenset[str] = frozenset({JobStatus.QUEUED.value, JobStatus.RUNNING.value, JobStatus.RETRYING.value})


def create_job(*, job_type: str, actor: ConfigsActor | None = None, priority: str = JobPriority.NORMAL.value, queue_name: str = "", parameters: dict[str, Any] | None = None, target_type: str = "", target_id: str = "", parent_job_id: int | None = None, module_id: int | None = None, idempotency_key: str = "", correlation_id: str | None = None, scheduled_at: Any = None, timeout_seconds: int = ConfigDefaults.JOB_DEFAULT_TIMEOUT_SECONDS, metadata: dict[str, Any] | None = None) -> Any:
    if job_type not in JobType.values():
        raise JobError(f"Unsupported job type: {job_type}.")
    manager = PlatformJobManager()
    if idempotency_key:
        existing = manager.latest_for_idempotency_key(idempotency_key)
        if existing is not None:
            return existing
    resolved_correlation = correlation_id or (actor.correlation_id if actor else generate_correlation_id())
    timeout_at = (scheduled_at or now()) + timezone.timedelta(seconds=timeout_seconds)
    payload = {"job_type": job_type, "priority": priority, "priority_rank": _priority_rank(priority), "queue_name": queue_name, "parameters": parameters or {}, "target_type": target_type, "target_id": str(target_id), "parent_job_id": parent_job_id, "module_id": module_id, "idempotency_key": idempotency_key, "correlation_id": resolved_correlation, "scheduled_at": scheduled_at, "timeout_at": timeout_at, "created_by": actor.actor_id if actor else "system", "metadata": metadata or {}}
    job = manager.create(**payload)
    emit_system_event(action=AuditAction.JOB_CREATED.value, target_type="platform_job", target_id=str(job.id), correlation_id=resolved_correlation, parameters={"job_type": job_type, "priority": priority})
    return job


def _priority_rank(priority: str) -> int:
    mapping = {JobPriority.LOW.value: 1, JobPriority.NORMAL.value: 2, JobPriority.HIGH.value: 3, JobPriority.CRITICAL.value: 4}
    return mapping.get(priority, 2)


def get_job(*, job_id: int) -> Any:
    job = PlatformJobManager().filter(id=job_id).first()
    if job is None:
        raise JobNotFoundError(f"Job {job_id} not found.")
    return job


def require_job_in_flight(*, job_id: int) -> Any:
    job = get_job(job_id=job_id)
    if job.status not in IN_FLIGHT_STATUSES:
        raise JobStateError(f"Job {job_id} is not in flight ({job.status}).")
    return job


def mark_running(*, job_id: int, worker_id: str = "", actor: ConfigsActor | None = None) -> Any:
    job = get_job(job_id=job_id)
    if job.status not in (JobStatus.QUEUED.value, JobStatus.RETRYING.value):
        raise JobStateError(f"Cannot start job {job_id} from status '{job.status}'.")
    PlatformJobManager().mark_running(job_id, worker_id=worker_id)
    emit_system_event(action=AuditAction.JOB_STARTED.value, target_type="platform_job", target_id=str(job_id), correlation_id=job.correlation_id, parameters={"job_type": job.job_type, "worker_id": worker_id})
    return get_job(job_id=job_id)


def heartbeat(*, job_id: int, progress_percent: int | None = None) -> Any:
    require_job_in_flight(job_id=job_id)
    PlatformJobManager().heartbeat(job_id, progress_percent=progress_percent)
    return get_job(job_id=job_id)


def mark_succeeded(*, job_id: int, result: dict[str, Any] | None = None) -> Any:
    job = get_job(job_id=job_id)
    if job.status not in (JobStatus.RUNNING.value, JobStatus.RETRYING.value):
        raise JobStateError(f"Cannot succeed job {job_id} from status '{job.status}'.")
    PlatformJobManager().mark_succeeded(job_id, result=result)
    emit_system_event(action=AuditAction.JOB_SUCCEEDED.value, target_type="platform_job", target_id=str(job_id), correlation_id=job.correlation_id, parameters={"job_type": job.job_type})
    return get_job(job_id=job_id)


def mark_failed(*, job_id: int, error: str, retryable: bool = True) -> Any:
    job = get_job(job_id=job_id)
    if job.status in TERMINAL_STATUSES:
        raise JobStateError(f"Job {job_id} is already terminal ({job.status}).")
    manager = PlatformJobManager()
    sanitized = sanitize_error_message(error)
    if retryable and should_retry_job(job.retry_count, ConfigDefaults.JOB_MAX_RETRIES):
        delay = compute_backoff_seconds(job.retry_count + 1)
        next_retry_at = now() + timezone.timedelta(seconds=delay)
        manager.mark_retrying(job_id, next_retry_at=next_retry_at, error=sanitized)
        emit_system_event(action=AuditAction.JOB_RETRIED.value, target_type="platform_job", target_id=str(job_id), correlation_id=job.correlation_id, parameters={"retry_count": job.retry_count + 1, "next_retry_at": next_retry_at.isoformat()})
    elif retryable:
        manager.mark_dead_letter(job_id, reason=sanitized)
        emit_failure(actor=None, action=AuditAction.JOB_DEAD_LETTERED.value, target_type="platform_job", target_id=str(job_id), correlation_id=job.correlation_id, parameters={"error": sanitized, "retry_count": job.retry_count})
    else:
        manager.mark_failed(job_id, error=sanitized)
        emit_failure(actor=None, action=AuditAction.JOB_FAILED.value, target_type="platform_job", target_id=str(job_id), correlation_id=job.correlation_id, parameters={"error": sanitized})
    return get_job(job_id=job_id)


def cancel_job(*, job_id: int, reason: str = "", actor: ConfigsActor | None = None) -> Any:
    job = get_job(job_id=job_id)
    if job.status in TERMINAL_STATUSES:
        raise JobStateError(f"Job {job_id} is already terminal ({job.status}).")
    PlatformJobManager().mark_cancelled(job_id, reason=sanitize_error_message(reason))
    emit_system_event(action=AuditAction.JOB_CANCELLED.value, target_type="platform_job", target_id=str(job_id), correlation_id=job.correlation_id, parameters={"reason": sanitize_error_message(reason)})
    return get_job(job_id=job_id)


def mark_timed_out(*, job_id: int) -> Any:
    job = get_job(job_id=job_id)
    PlatformJobManager().mark_timed_out(job_id)
    emit_failure(actor=None, action=AuditAction.JOB_FAILED.value, target_type="platform_job", target_id=str(job_id), correlation_id=job.correlation_id, parameters={"timed_out": True})
    return get_job(job_id=job_id)


def requeue_retries(*, limit: int = 100) -> int:
    manager = PlatformJobManager()
    due = list(manager.due_for_retry()[:limit])
    requeued = 0
    for job in due:
        manager.filter(id=job.id).update(status=JobStatus.QUEUED.value, next_retry_at=None)
        requeued += 1
    return requeued


def sweep_timed_out(*, limit: int = 100) -> int:
    manager = PlatformJobManager()
    overdue = list(manager.overdue()[:limit])
    swept = 0
    for job in overdue:
        manager.mark_timed_out(job.id)
        swept += 1
    return swept


def sweep_stale_heartbeats(*, threshold_seconds: int = 300) -> int:
    return PlatformJobManager().cancel_stale_heartbeat(threshold_seconds=threshold_seconds)


def claim_next_job(*, worker_id: str, job_types: list[str] | None = None) -> Any | None:
    manager = PlatformJobManager()
    queryset = manager.queued()
    if job_types:
        queryset = queryset.by_type(job_types[0]) if len(job_types) == 1 else queryset.filter(job_type__in=job_types)
    with transaction.atomic():
        job = queryset.due().select_for_update(skip_locked=True).ordered_for_worker().first()
        if job is None:
            return None
        manager.mark_running(job.id, worker_id=worker_id)
    return get_job(job_id=job.id)


def queue_depth() -> int:
    return PlatformJobManager().queue_depth()


def queue_depth_by_type() -> dict[str, int]:
    return PlatformJobManager().queue_depth_by_type()


def job_summary(*, since: Any = None) -> dict[str, Any]:
    manager = PlatformJobManager()
    queryset = manager.get_queryset()
    if since is not None:
        queryset = queryset.created_since(since)
    return {"total": queryset.count(), "queued": queryset.queued().count(), "running": queryset.running().count(), "retrying": queryset.retrying().count(), "succeeded": queryset.succeeded().count(), "failed": queryset.failed().count(), "dead_letter": queryset.dead_letter().count(), "timed_out": queryset.timed_out().count()}


def list_jobs(*, actor: ConfigsActor, status: str | None = None, job_type: str | None = None, limit: int = 50, offset: int = 0) -> dict[str, Any]:
    manager = PlatformJobManager()
    queryset = manager.get_queryset()
    if status:
        queryset = queryset.filter(status=status)
    if job_type:
        queryset = queryset.by_type(job_type)
    total = queryset.count()
    jobs = list(queryset.ordered_newest()[max(0, offset):max(0, offset) + max(1, min(limit, 500))])
    return {"total": total, "count": len(jobs), "jobs": [_serialize_job(job) for job in jobs]}


def _serialize_job(job: Any) -> dict[str, Any]:
    return {"id": job.id, "job_type": job.job_type, "status": job.status, "priority": job.priority, "retry_count": job.retry_count, "progress_percent": job.progress_percent, "target_type": job.target_type, "target_id": job.target_id, "correlation_id": job.correlation_id, "scheduled_at": job.scheduled_at.isoformat() if job.scheduled_at else None, "started_at": job.started_at.isoformat() if job.started_at else None, "completed_at": job.completed_at.isoformat() if job.completed_at else None, "error_message": job.error_message}


def run_synchronously(*, job_type: str, func: Callable[..., Any], parameters: dict[str, Any] | None = None, actor: ConfigsActor | None = None, priority: str = JobPriority.NORMAL.value) -> dict[str, Any]:
    job = create_job(job_type=job_type, actor=actor, priority=priority, parameters=parameters or {})
    mark_running(job_id=job.id, worker_id="sync", actor=actor)
    try:
        result = func(**parameters) if parameters else func()
        mark_succeeded(job_id=job.id, result=result if isinstance(result, dict) else {"result": result})
        return {"job_id": job.id, "status": JobStatus.SUCCEEDED.value, "result": result}
    except Exception as exc:
        mark_failed(job_id=job.id, error=sanitize_error_message(exc), retryable=False)
        raise


def prune_old_jobs(*, older_than_days: int = ConfigDefaults.JOB_HISTORY_RETENTION_DAYS) -> int:
    cutoff = now() - timezone.timedelta(days=older_than_days)
    return PlatformJobManager().prune_terminal_before(cutoff)