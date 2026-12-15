# apps/reporting/tasks/snapshots/rollup_reconciliation.py
from celery import shared_task

from apps.reporting.services.snapshot import snapshot_reconciliation
from apps.reporting.tasks.base import current_date_window, resolve_scope_for_tenant

__all__ = ["rollup_reconciliation"]


@shared_task(name="reporting.tasks.snapshots.rollup_reconciliation", bind=True, max_retries=3, default_retry_delay=120)
def rollup_reconciliation(self, tenant_id, start_date_iso=None, end_date_iso=None):
    try:
        if start_date_iso and end_date_iso:
            from datetime import date
            start_date = date.fromisoformat(start_date_iso)
            end_date = date.fromisoformat(end_date_iso)
        else:
            start_date, end_date = current_date_window(days=1)
        scope = resolve_scope_for_tenant(tenant_id, start_date=start_date, end_date=end_date)
        result = snapshot_reconciliation.reconcile_range(scope, start_date, end_date, system=True)
        return {"tenant_id": str(tenant_id), "reconciled": result["reconciled"], "drifted": result["drifted"], "start_date": start_date.isoformat(), "end_date": end_date.isoformat()}
    except Exception as exc:
        try:
            raise self.retry(exc=exc)
        except self.MaxRetriesExceededError:
            return {"tenant_id": str(tenant_id), "reconciled": 0, "drifted": 0, "error": f"{exc.__class__.__name__}: {exc}"}