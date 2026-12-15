# apps/reporting/tests/tasks/test_rollup_daily_sales.py
from datetime import date, datetime, timezone as dt_timezone

from apps.reporting.models import DailySalesAggregate
from apps.reporting.tasks.snapshots.rollup_daily_sales import rollup_daily_sales

__all__ = []


def test_rollup_daily_sales_creates_rows(tenant_for_task, override_provider, warehouse_for_task):
    from types import SimpleNamespace
    ts = datetime(2026, 1, 15, 10, 0, tzinfo=dt_timezone.utc)
    override_provider("sales", "get_orders", lambda scope, **kw: [
        SimpleNamespace(
            warehouse_id=warehouse_for_task.pk, customer_id=None, status="confirmed",
            created_at=ts, total_amount=500, total_ordered_quantity=5,
            total_reserved_quantity=0, total_fulfilled_quantity=0,
            total_dispatched_quantity=0, total_returned_quantity=0, currency="USD",
        ),
    ])
    result = rollup_daily_sales.apply(args=(str(tenant_for_task.pk), "2026-01-15", "2026-01-15"))
    payload = result.result
    assert payload["rows"] == 1
    row = DailySalesAggregate.objects.get(tenant=tenant_for_task, snapshot_date=date(2026, 1, 15))
    assert row.order_count == 1
    assert row.quantity_ordered == 5