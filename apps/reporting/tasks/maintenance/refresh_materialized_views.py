# apps/reporting/tasks/maintenance/refresh_materialized_views.py
from celery import shared_task

__all__ = ["refresh_materialized_views"]


@shared_task(name="reporting.tasks.maintenance.refresh_materialized_views")
def refresh_materialized_views():
    return {"refreshed": 0, "note": "no materialized views configured"}