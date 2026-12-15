# apps/reporting/tests/tasks/test_rollup_daily_movements.py
from datetime import date, datetime, timezone as dt_timezone

from apps.reporting.models import DailyMovementAggregate
from apps.reporting.tasks.snapshots.rollup_daily_movements import rollup_daily_movements

__all__ = []


def test_rollup_daily_movements_creates_rows(tenant_for_task, override_provider, warehouse_for_task, product_for_task):
    from types import SimpleNamespace
    ts = datetime(2026, 1, 15, 12, 0, tzinfo=dt_timezone.utc)
    override_provider("inventory", "get_movements", lambda scope, **kw: [
        SimpleNamespace(
            warehouse_id=warehouse_for_task.pk, product_id=product_for_task.pk, reason_id=None,
            quantity=10, direction="in", occurred_at=ts,
        ),
    ])
    result = rollup_daily_movements.apply(args=(str(tenant_for_task.pk), "2026-01-15", "2026-01-15"))
    payload = result.result
    assert payload["rows"] == 1
    row = DailyMovementAggregate.objects.get(tenant=tenant_for_task, snapshot_date=date(2026, 1, 15))
    assert row.stock_in == 10
    assert row.movement_count == 1


def test_rollup_daily_movements_empty_provider(tenant_for_task, override_provider):
    override_provider("inventory", "get_movements", lambda scope, **kw: [])
    result = rollup_daily_movements.apply(args=(str(tenant_for_task.pk), "2026-01-15", "2026-01-15"))
    assert result.result["rows"] == 0