# apps/reporting/tests/tasks/test_rollup_daily_procurement.py
from datetime import date, datetime, timezone as dt_timezone

from apps.reporting.models import DailyProcurementAggregate
from apps.reporting.tasks.snapshots.rollup_daily_procurement import rollup_daily_procurement

__all__ = []


def test_rollup_daily_procurement_creates_rows(tenant_for_task, override_provider, warehouse_for_task):
    from types import SimpleNamespace
    ts = datetime(2026, 1, 15, 9, 0, tzinfo=dt_timezone.utc)
    override_provider("procurement", "get_purchase_orders", lambda scope, **kw: [
        SimpleNamespace(
            destination_warehouse_id=warehouse_for_task.pk, supplier_id=None,
            status="approved", created_at=ts, total_amount=1000, currency="USD",
        ),
    ])
    override_provider("procurement", "get_purchase_order_lines", lambda scope, **kw: [])
    result = rollup_daily_procurement.apply(args=(str(tenant_for_task.pk), "2026-01-15", "2026-01-15"))
    assert result.result["rows"] == 1
    assert DailyProcurementAggregate.objects.filter(tenant=tenant_for_task, snapshot_date=date(2026, 1, 15)).count() == 1