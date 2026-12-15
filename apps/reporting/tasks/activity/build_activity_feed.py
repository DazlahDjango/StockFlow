# apps/reporting/tasks/activity/build_activity_feed.py
from celery import shared_task

from apps.reporting.services.activity import activity_ingest
from apps.reporting.tasks.base import current_date_window, resolve_scope_for_tenant

__all__ = ["build_activity_feed"]


@shared_task(name="reporting.tasks.activity.build_activity_feed", bind=True, max_retries=3, default_retry_delay=60)
def build_activity_feed(self, tenant_id, days=30, limit=500, warehouse_ids=None):
    try:
        start_date, end_date = current_date_window(days=days)
        scope = resolve_scope_for_tenant(tenant_id, start_date=start_date, end_date=end_date, warehouse_ids=warehouse_ids)
        result = activity_ingest.ingest_all(scope, days=days, limit=limit, system=True)
        return {"tenant_id": str(tenant_id), **result}
    except Exception as exc:
        try:
            raise self.retry(exc=exc)
        except self.MaxRetriesExceededError:
            return {"tenant_id": str(tenant_id), "error": f"{exc.__class__.__name__}: {exc}"}