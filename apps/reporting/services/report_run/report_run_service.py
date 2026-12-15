# apps/reporting/services/report_run/report_run_service.py
import time
from contextlib import contextmanager

from django.db import transaction
from django.utils import timezone

from apps.reporting.models import ReportRun
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.audit import ReportingAudit

__all__ = [
    "record",
    "record_success",
    "record_failure",
    "list_runs",
    "get_run",
    "summary",
    "prune",
    "run_timer",
]


def _duration_ms(started_at):
    return int(max((timezone.now() - started_at).total_seconds(), 0) * 1000)


@transaction.atomic
def record(scope, *, report_key, duration_ms=0, row_count=0, succeeded=True, error_message="", parameters=None, actor=None, warehouse=None, metadata=None):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    run = ReportRun.objects.create(
        tenant=scope.tenant,
        report_key=report_key,
        actor=_resolve_user(actor or current_actor()),
        warehouse=warehouse,
        scope_payload=scope.to_payload(),
        parameters=parameters if parameters is not None else None,
        duration_ms=max(int(duration_ms or 0), 0),
        row_count=max(int(row_count or 0), 0),
        succeeded=bool(succeeded),
        error_message=str(error_message or ""),
        metadata=metadata or None,
    )
    if succeeded:
        ReportingAudit.record_report_run(
            report_run=run,
            actor=actor,
            tenant=scope.tenant,
            event_code="reporting.report_run_recorded",
        )
    else:
        ReportingAudit.record_report_run(
            report_run=run,
            actor=actor,
            tenant=scope.tenant,
            event_code="reporting.report_run_failed",
        )
    return run


def record_success(scope, *, report_key, duration_ms=0, row_count=0, parameters=None, actor=None, warehouse=None, metadata=None):
    return record(
        scope,
        report_key=report_key,
        duration_ms=duration_ms,
        row_count=row_count,
        succeeded=True,
        parameters=parameters,
        actor=actor,
        warehouse=warehouse,
        metadata=metadata,
    )


def record_failure(scope, *, report_key, duration_ms=0, error_message="", parameters=None, actor=None, warehouse=None, metadata=None):
    return record(
        scope,
        report_key=report_key,
        duration_ms=duration_ms,
        row_count=0,
        succeeded=False,
        error_message=error_message,
        parameters=parameters,
        actor=actor,
        warehouse=warehouse,
        metadata=metadata,
    )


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


def list_runs(scope, *, report_key=None, days=None, limit=100):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(current_actor(), scope)
    from apps.reporting.services.data import reporting as reporting_data
    qs = reporting_data.get_report_runs(scope, report_key=report_key, days=days)
    return qs[:limit]


def get_run(scope, run_id):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(current_actor(), scope)
    return ReportRun.objects.for_scope(scope).filter(pk=run_id).first()


def summary(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(current_actor(), scope)
    from django.db.models import Avg, Count, Q
    qs = ReportRun.objects.for_scope(scope).filter(created_at__gte=timezone.now() - timezone.timedelta(days=days))
    agg = qs.aggregate(
        total=Count("id"),
        succeeded=Count("id", filter=Q(succeeded=True)),
        failed=Count("id", filter=Q(succeeded=False)),
        avg_duration_ms=Avg("duration_ms"),
        total_rows=Count("id"),
    )
    return {
        "total": agg["total"] or 0,
        "succeeded": agg["succeeded"] or 0,
        "failed": agg["failed"] or 0,
        "avg_duration_ms": round(float(agg["avg_duration_ms"] or 0), 2),
        "days": days,
    }


@transaction.atomic
def prune(scope, *, before=None, actor=None):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    qs = ReportRun.objects.for_scope(scope)
    if before is not None:
        qs = qs.filter(created_at__lt=before)
    count = qs.count()
    qs.delete()
    return count


@contextmanager
def run_timer():
    started = timezone.now()
    state = {"started_at": started, "duration_ms": 0}
    try:
        yield state
    finally:
        state["duration_ms"] = _duration_ms(started)