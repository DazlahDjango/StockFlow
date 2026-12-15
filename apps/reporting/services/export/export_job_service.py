# apps/reporting/services/export/export_job_service.py
import hashlib
from datetime import timedelta

from django.core.files.base import ContentFile
from django.db import transaction
from django.utils import timezone

from apps.reporting.constants import (
    EXPORT_JOB_DEFAULT_RETENTION_DAYS,
    EXPORT_JOB_MAX_ROWS,
    EXPORT_STATUS_CANCELLED,
    EXPORT_STATUS_COMPLETED,
    EXPORT_STATUS_FAILED,
    EXPORT_STATUS_PENDING,
    EXPORT_STATUS_RUNNING,
)
from apps.reporting.exceptions import (
    ReportingExportEmpty,
    ReportingExportExpired,
    ReportingExportFormatInvalid,
    ReportingExportJobNotFound,
    ReportingExportNotReady,
    ReportingExportStateTransitionError,
    ReportingExportTooLarge,
)
from apps.reporting.models import ReportExportJob
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import (
    ReportingGuard,
    assert_export_access,
    assert_export_job_owner,
)
from apps.reporting.services.audit import ReportingAudit
from apps.reporting.services.export.export_renderers import ExportRendererError, render
from apps.reporting.services.execution import report_executor

__all__ = [
    "create",
    "create_for_report",
    "get",
    "list_jobs",
    "cancel",
    "delete",
    "mark_running",
    "mark_completed",
    "mark_failed",
    "download_payload",
    "prune_expired",
]


def _idempotency_key(scope, report_key, export_format, params):
    raw = f"{scope.tenant_id}|{report_key}|{export_format}|{sorted((params or {}).items())}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:64]


def _resolve_row_limit():
    return EXPORT_JOB_MAX_ROWS


def _resolve_retention_days(retention_days=None):
    value = retention_days if retention_days is not None else EXPORT_JOB_DEFAULT_RETENTION_DAYS
    if value < 1:
        return 1
    return value


@transaction.atomic
def create(scope, *, report_key, export_format, params=None, idempotency_key=None, retention_days=None, actor=None, warehouse=None):
    ReportingGuard.assert_scope(scope)
    actor = actor or current_actor()
    assert_export_access(actor, scope)
    fmt = (export_format or "").lower()
    if fmt not in ("csv", "xlsx", "pdf"):
        raise ReportingExportFormatInvalid(f"Unsupported export format: {export_format!r}.")
    idem = idempotency_key or _idempotency_key(scope, report_key, fmt, params)
    existing = ReportExportJob.objects.for_scope(scope).filter(idempotency_key=idem).first()
    if existing is not None:
        return existing
    job = ReportExportJob.objects.create(
        tenant=scope.tenant,
        report_key=report_key,
        format=fmt,
        status=EXPORT_STATUS_PENDING,
        requested_by=_resolve_user(actor),
        warehouse=warehouse,
        parameters=params or None,
        scope_payload=scope.to_payload(),
        retention_days=_resolve_retention_days(retention_days),
        idempotency_key=idem,
    )
    ReportingAudit.record_export_job(
        export_job=job,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.export_job_created",
    )
    return job


def create_for_report(scope, *, report_key, export_format, params=None, idempotency_key=None, retention_days=None, actor=None, warehouse=None):
    from apps.reporting.services.access.resolver import resolve_definition
    definition = resolve_definition(report_key)
    job = create(
        scope,
        report_key=report_key,
        export_format=export_format,
        params=params,
        idempotency_key=idempotency_key,
        retention_days=retention_days,
        actor=actor,
        warehouse=warehouse,
    )
    job.report_name = job.report_name or definition.label or report_key
    if definition.label and not job.report_name:
        job.save(update_fields=["report_name", "updated_at"])
    return job


def _resolve_user(actor):
    if actor is None:
        return None
    user = getattr(actor, "user", None)
    if user is not None and hasattr(user, "_meta"):
        return user
    if hasattr(actor, "_meta"):
        return actor
    user_id = getattr(actor, "user_id", None)
    if not user_id:
        return None
    from django.contrib.auth import get_user_model
    try:
        return get_user_model().objects.filter(pk=user_id).first()
    except Exception:
        return None


def get(scope, job_id):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(current_actor(), scope)
    job = ReportExportJob.objects.for_scope(scope).filter(pk=job_id).first()
    if job is None:
        raise ReportingExportJobNotFound("Export job not found.", details={"job_id": str(job_id)})
    return job


def list_jobs(scope, *, status=None, report_key=None, limit=100):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(current_actor(), scope)
    qs = ReportExportJob.objects.for_scope(scope)
    if status:
        qs = qs.filter(status=status)
    if report_key:
        qs = qs.filter(report_key=report_key)
    return qs.order_by("-created_at", "-id")[:limit]


@transaction.atomic
def cancel(scope, job_id, *, actor=None):
    ReportingGuard.assert_scope(scope)
    actor = actor or current_actor()
    ReportingGuard.assert_actor_can_view(actor, scope)
    job = get(scope, job_id)
    assert_export_job_owner(actor, job)
    if job.status in (EXPORT_STATUS_COMPLETED, EXPORT_STATUS_FAILED, EXPORT_STATUS_CANCELLED):
        raise ReportingExportStateTransitionError(
            f"Cannot cancel job in state {job.status!r}.",
            details={"job_id": str(job.id), "status": job.status},
        )
    job.mark_cancelled()
    ReportingAudit.record_export_job(
        export_job=job,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.export_job_cancelled",
    )
    return job


@transaction.atomic
def delete(scope, job_id, *, actor=None):
    ReportingGuard.assert_scope(scope)
    actor = actor or current_actor()
    ReportingGuard.assert_actor_can_view(actor, scope)
    job = get(scope, job_id)
    assert_export_job_owner(actor, job)
    job.soft_delete(by=_resolve_user(actor))
    ReportingAudit.record_export_job(
        export_job=job,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.export_job_deleted",
    )
    return True


@transaction.atomic
def mark_running(job_id, *, task_id=None, actor=None):
    job = ReportExportJob.objects.select_for_update().filter(pk=job_id).first()
    if job is None:
        raise ReportingExportJobNotFound("Export job not found.", details={"job_id": str(job_id)})
    if job.status not in (EXPORT_STATUS_PENDING,):
        raise ReportingExportStateTransitionError(
            f"Cannot start job in state {job.status!r}.",
            details={"job_id": str(job.id), "status": job.status},
        )
    job.mark_running(task_id=task_id)
    ReportingAudit.record_export_job(
        export_job=job,
        actor=actor,
        tenant=job.tenant,
        event_code="reporting.export_job_started",
    )
    return job


@transaction.atomic
def mark_completed(job_id, *, content, file_name, content_type, row_count, actor=None):
    job = ReportExportJob.objects.filter(pk=job_id).first()
    if job is None:
        raise ReportingExportJobNotFound("Export job not found.", details={"job_id": str(job_id)})
    if job.status not in (EXPORT_STATUS_RUNNING,):
        raise ReportingExportStateTransitionError(
            f"Cannot complete job in state {job.status!r}.",
            details={"job_id": str(job.id), "status": job.status},
        )
    if row_count <= 0:
        raise ReportingExportEmpty("Export would contain no rows.", details={"job_id": str(job.id)})
    if row_count > _resolve_row_limit():
        raise ReportingExportTooLarge(
            f"Export row count {row_count} exceeds limit {_resolve_row_limit()}.",
            details={"job_id": str(job.id), "row_count": row_count},
        )
    job.file.save(file_name, ContentFile(content), save=False)
    job.mark_completed(
        file_name=file_name,
        file_size=len(content),
        content_type=content_type,
        row_count=row_count,
    )
    ReportingAudit.record_export_job(
        export_job=job,
        actor=actor,
        tenant=job.tenant,
        event_code="reporting.export_job_completed",
        metadata={"row_count": row_count, "file_size": len(content)},
    )
    return job


@transaction.atomic
def mark_failed(job_id, *, error_message="", actor=None):
    job = ReportExportJob.objects.filter(pk=job_id).first()
    if job is None:
        raise ReportingExportJobNotFound("Export job not found.", details={"job_id": str(job_id)})
    if job.status in (EXPORT_STATUS_COMPLETED, EXPORT_STATUS_CANCELLED):
        raise ReportingExportStateTransitionError(
            f"Cannot fail job in state {job.status!r}.",
            details={"job_id": str(job.id), "status": job.status},
        )
    job.mark_failed(error_message=error_message)
    ReportingAudit.record_export_job(
        export_job=job,
        actor=actor,
        tenant=job.tenant,
        event_code="reporting.export_job_failed",
        metadata={"error_message": error_message},
    )
    return job


def download_payload(scope, job_id, *, actor=None):
    ReportingGuard.assert_scope(scope)
    actor = actor or current_actor()
    ReportingGuard.assert_actor_can_view(actor, scope)
    ReportingGuard.assert_policy(actor, "reporting.export.download")
    job = get(scope, job_id)
    if job.status != EXPORT_STATUS_COMPLETED:
        raise ReportingExportNotReady(
            f"Export job is not completed (status={job.status!r}).",
            details={"job_id": str(job.id), "status": job.status},
        )
    if job.expires_at and job.expires_at <= timezone.now():
        raise ReportingExportExpired("Export file has expired.", details={"job_id": str(job.id)})
    if not job.file:
        raise ReportingExportNotReady("Export file is not available.", details={"job_id": str(job.id)})
    ReportingAudit.record_export_job(
        export_job=job,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.export_job_downloaded",
    )
    return {
        "file": job.file,
        "file_name": job.file_name or f"{job.report_key}.{job.format}",
        "content_type": job.content_type or "application/octet-stream",
        "file_size": job.file_size or 0,
    }


@transaction.atomic
def prune_expired(*, now=None, actor=None):
    now = now or timezone.now()
    qs = ReportExportJob.objects.filter(expires_at__lte=now, is_deleted=False).exclude(status=EXPORT_STATUS_CANCELLED)
    count = qs.count()
    for job in qs:
        if job.file:
            try:
                job.file.delete(save=False)
            except Exception:
                pass
        job.soft_delete(by=_resolve_user(actor))
        ReportingAudit.record_export_job(
            export_job=job,
            actor=actor,
            tenant=job.tenant,
            event_code="reporting.export_job_expired",
        )
    return count