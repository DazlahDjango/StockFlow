# apps/reporting/services/execution/report_executor.py
import time

from apps.reporting.exceptions import (
    ReportingDomainError,
    ReportingProviderExecutionError,
)
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.access.resolver import resolve_callable, resolve_definition
from apps.reporting.services.audit import ReportingAudit
from apps.reporting.services.report_run import report_run_service

__all__ = ["run_report", "execute_report"]


def _row_count(result):
    if result is None:
        return 0
    if isinstance(result, dict):
        for key in ("rows", "items", "results", "series", "segments", "data"):
            value = result.get(key)
            if isinstance(value, (list, tuple)):
                return len(value)
        return 1
    if isinstance(result, (list, tuple, set)):
        return len(result)
    if hasattr(result, "count") and callable(getattr(result, "count")):
        try:
            return int(result.count())
        except Exception:
            return 0
    return 1


def run_report(scope, report_key, *, params=None, actor=None, record=True, audit=True):
    ReportingGuard.assert_scope(scope)
    actor = actor or current_actor()
    ReportingGuard.assert_actor_can_view(actor, scope)
    definition, provider = resolve_callable(report_key)
    ReportingGuard.assert_report_access(actor, scope, definition.permission)
    call_params = dict(params or {})
    started = time.monotonic()
    try:
        result = provider(scope, **call_params)
        succeeded = True
        error_message = ""
    except ReportingDomainError:
        raise
    except Exception as exc:
        succeeded = False
        error_message = f"{exc.__class__.__name__}: {exc}"
        duration_ms = int((time.monotonic() - started) * 1000)
        if record:
            report_run_service.record_failure(
                scope,
                report_key=report_key,
                duration_ms=duration_ms,
                error_message=error_message,
                parameters=call_params,
                actor=actor,
            )
        raise ReportingProviderExecutionError(
            f"Report {report_key!r} failed to execute: {exc}",
            details={"report_key": report_key, "provider": definition.provider},
        ) from exc
    duration_ms = int((time.monotonic() - started) * 1000)
    rows = _row_count(result)
    if record:
        report_run_service.record_success(
            scope,
            report_key=report_key,
            duration_ms=duration_ms,
            row_count=rows,
            parameters=call_params,
            actor=actor,
        )
    if audit:
        ReportingAudit.record_report(
            report_key=report_key,
            actor=actor,
            tenant=scope.tenant,
            event_code=f"reporting.{report_key.split('.')[0]}_viewed",
            metadata={"duration_ms": duration_ms, "row_count": rows},
        )
    return result


def execute_report(scope, report_key, *, params=None, actor=None):
    return run_report(scope, report_key, params=params, actor=actor, record=True, audit=True)