# apps/reporting/tests/tasks/test_rollup_daily_warehouse.py
from datetime import date

from apps.reporting.models import DailyWarehouseAggregate
from apps.reporting.tasks.snapshots.rollup_daily_warehouse import rollup_daily_warehouse

__all__ = []


def test_rollup_daily_warehouse_creates_rows(tenant_for_task, override_provider, warehouse_for_task):
    override_provider("warehouse", "get_warehouses", lambda scope, **kw: [warehouse_for_task])
    override_provider("inventory", "get_balances", lambda scope, **kw: [])
    result = rollup_daily_warehouse.apply(args=(str(tenant_for_task.pk), "2026-01-15", "2026-01-15"))
    assert result.result["rows"] == 1
    assert DailyWarehouseAggregate.objects.filter(tenant=tenant_for_task, snapshot_date=date(2026, 1, 15)).count() == 1