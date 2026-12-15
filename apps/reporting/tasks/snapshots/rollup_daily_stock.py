# apps/reporting/tasks/snapshots/rollup_daily_stock.py
from celery import shared_task
from django.utils import timezone

from apps.reporting.exceptions import ReportingTenantRequired
from apps.reporting.services.snapshot import daily_stock_snapshot
from apps.reporting.tasks.base import current_date_window, resolve_scope_for_tenant

__all__ = ["rollup_daily_stock"]


@shared_task(name="reporting.tasks.snapshots.rollup_daily_stock", bind=True, max_retries=3, default_retry_delay=60)
def rollup_daily_stock(self, tenant_id, start_date_iso=None, end_date_iso=None, warehouse_ids=None):
    try:
        if start_date_iso and end_date_iso:
            from datetime import date
            start_date = date.fromisoformat(start_date_iso)
            end_date = date.fromisoformat(end_date_iso)
        else:
            start_date, end_date = current_date_window(days=1)
        scope = resolve_scope_for_tenant(tenant_id, start_date=start_date, end_date=end_date, warehouse_ids=warehouse_ids)
        count = daily_stock_snapshot.build_range(scope, start_date, end_date, system=True)
        return {"tenant_id": str(tenant_id), "rows": count, "start_date": start_date.isoformat(), "end_date": end_date.isoformat()}
    except ReportingTenantRequired as exc:
        return {"tenant_id": str(tenant_id), "rows": 0, "error": f"{exc.__class__.__name__}: {exc}"}
    except Exception as exc:
        try:
            raise self.retry(exc=exc)
        except self.MaxRetriesExceededError:
            return {"tenant_id": str(tenant_id), "rows": 0, "error": f"{exc.__class__.__name__}: {exc}"}