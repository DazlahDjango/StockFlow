# apps/reporting/services/export/export_dispatch.py
from apps.reporting.exceptions import ReportingExportJobNotFound
from apps.reporting.models import ReportExportJob
from apps.reporting.services.audit import ReportingAudit

__all__ = ["enqueue_export", "cancel_export_task"]


def enqueue_export(job_id, *, actor=None):
    job = ReportExportJob.objects.filter(pk=job_id).first()
    if job is None:
        raise ReportingExportJobNotFound("Export job not found.", details={"job_id": str(job_id)})
    from apps.reporting.tasks.exports.generate_report_export import generate_report_export
    async_result = generate_report_export.delay(job.pk, str(job.tenant_id))
    job.task_id = getattr(async_result, "id", "") or job.task_id or ""
    job.save(update_fields=["task_id", "updated_at"])
    return {"job_id": str(job.pk), "task_id": job.task_id}


def cancel_export_task(job_id, *, task_id=None):
    job = ReportExportJob.objects.filter(pk=job_id).first()
    if job is None:
        return False
    resolved_task_id = task_id or job.task_id
    if not resolved_task_id:
        return False
    try:
        from config.celery import app as celery_app
        celery_app.control.revoke(resolved_task_id, terminate=False)
        return True
    except Exception:
        return False