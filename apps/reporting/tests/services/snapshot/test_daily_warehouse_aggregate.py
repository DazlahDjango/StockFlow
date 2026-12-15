# apps/reporting/tests/services/snapshot/test_daily_warehouse_aggregate.py
from datetime import date

from apps.reporting.models import DailyWarehouseAggregate
from apps.reporting.services.snapshot import daily_warehouse_aggregate

__all__ = []


def test_upsert_creates_one_row_per_warehouse(scope, reporting_warehouse, reporting_second_warehouse, override_provider):
    from types import SimpleNamespace
    override_provider("warehouse", "get_warehouses", lambda scope, **kw: [reporting_warehouse, reporting_second_warehouse])
    override_provider("inventory", "get_balances", lambda scope, **kw: [])
    count = daily_warehouse_aggregate.upsert_for_tenant(scope, date(2026, 1, 15), actor=scope.actor)
    assert count == 2
    assert DailyWarehouseAggregate.objects.for_scope(scope).filter(snapshot_date=date(2026, 1, 15)).count() == 2


def test_upsert_empty_returns_zero(scope, override_provider):
    override_provider("warehouse", "get_warehouses", lambda scope, **kw: [])
    override_provider("inventory", "get_balances", lambda scope, **kw: [])
    count = daily_warehouse_aggregate.upsert_for_tenant(scope, date(2026, 1, 15), actor=scope.actor)
    assert count == 0