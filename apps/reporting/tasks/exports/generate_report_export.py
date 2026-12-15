# apps/reporting/tasks/exports/generate_report_export.py
from celery import shared_task
from django.utils import timezone

from apps.reporting.exceptions import (
    ReportingExportStateTransitionError,
    ReportingExportTooLarge,
)
from apps.reporting.models import ReportExportJob
from apps.reporting.services._context import current_actor
from apps.reporting.access.report_scope import ReportScope, ReportScopeError
from apps.reporting.services.audit import ReportingAudit
from apps.reporting.services.export import export_job_service, export_renderers
from apps.reporting.services.execution import report_executor

__all__ = ["generate_report_export"]


def _scope_from_job(job):
    from apps.tenants.models import Tenant
    tenant = Tenant.objects.all_tenants().filter(pk=job.tenant_id).first()
    if tenant is None:
        raise ReportScopeError("Tenant not found for export job.")
    payload = job.scope_payload or {}
    start_date = payload.get("start_date")
    end_date = payload.get("end_date")
    if start_date and end_date:
        from datetime import date
        start_date = date.fromisoformat(start_date)
        end_date = date.fromisoformat(end_date)
    warehouse_ids = payload.get("warehouse_ids")
    return ReportScope(
        tenant=tenant,
        warehouse_ids=frozenset(int(w) for w in warehouse_ids) if warehouse_ids else None,
        start_date=start_date,
        end_date=end_date,
        timezone_name=payload.get("timezone") or "UTC",
        actor=None,
        membership=None,
        filters=payload.get("filters") or {},
    )


def _is_cancelled(job_id):
    job = ReportExportJob.objects.filter(pk=job_id).first()
    if job is None:
        return True
    return job.status in ("cancelled", "failed")


@shared_task(name="reporting.tasks.exports.generate_report_export", bind=True, max_retries=1, default_retry_delay=120)
def generate_report_export(self, job_id, tenant_id):
    job = ReportExportJob.objects.filter(pk=job_id).first()
    if job is None:
        return {"job_id": str(job_id), "status": "missing"}
    if str(job.tenant_id) != str(tenant_id):
        return {"job_id": str(job_id), "status": "tenant_mismatch"}
    if job.status != "pending":
        return {"job_id": str(job_id), "status": f"skipped:{job.status}"}
    try:
        export_job_service.mark_running(job.pk, task_id=getattr(self.request, "id", None))
        scope = _scope_from_job(job)
        from apps.reporting.access.report_scope import ReportScope as _RS
        scope = _RS(
            tenant=scope.tenant,
            warehouse_ids=scope.warehouse_ids,
            start_date=scope.start_date,
            end_date=scope.end_date,
            timezone_name=scope.timezone_name,
            actor=None,
            membership=None,
            filters=scope.filters,
        )
        result = report_executor.run_report(
            scope,
            job.report_key,
            params=job.parameters or {},
            actor=None,
            record=False,
            audit=False,
            system=True,
        )
        rendered = export_renderers.render(
            job.format,
            result,
            filename=f"{job.report_key.replace('.', '_')}_{timezone.now().strftime('%Y%m%d_%H%M%S')}.{job.format}",
        )
        if rendered["row_count"] > 0:
            try:
                export_job_service.mark_completed(
                    job.pk,
                    content=rendered["content"],
                    file_name=rendered["file_name"],
                    content_type=rendered["content_type"],
                    row_count=rendered["row_count"],
                    actor=None,
                )
            except ReportingExportStateTransitionError:
                if _is_cancelled(job.pk):
                    return {"job_id": str(job_id), "status": "cancelled"}
                raise
        else:
            export_job_service.mark_failed(job.pk, error_message="Export would contain no rows.", actor=None)
        return {"job_id": str(job_id), "status": "completed", "row_count": rendered["row_count"]}
    except ReportingExportTooLarge as exc:
        try:
            export_job_service.mark_failed(job.pk, error_message=str(exc), actor=None)
        except Exception:
            pass
        return {"job_id": str(job_id), "status": "failed", "error": str(exc)}
    except Exception as exc:
        try:
            export_job_service.mark_failed(job.pk, error_message=f"{exc.__class__.__name__}: {exc}", actor=None)
        except Exception:
            pass
        return {"job_id": str(job_id), "status": "failed", "error": f"{exc.__class__.__name__}: {exc}"}