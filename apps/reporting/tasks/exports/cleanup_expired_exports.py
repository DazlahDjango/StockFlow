# apps/reporting/tasks/exports/cleanup_expired_exports.py
from celery import shared_task

from apps.reporting.services.export import export_job_service

__all__ = ["cleanup_expired_exports"]


@shared_task(name="reporting.tasks.exports.cleanup_expired_exports")
def cleanup_expired_exports():
    count = export_job_service.prune_expired()
    return {"pruned": count}