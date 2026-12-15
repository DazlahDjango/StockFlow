# apps/reporting/tests/tasks/test_rollup_daily_stock.py
from datetime import date

import pytest

from apps.reporting.models import DailyStockSnapshot
from apps.reporting.services.snapshot import daily_stock_snapshot
from apps.reporting.tasks.base import resolve_scope_for_tenant, current_date_window
from apps.reporting.tasks.snapshots.rollup_daily_stock import rollup_daily_stock

__all__ = []


def test_rollup_daily_stock_creates_snapshot_rows(tenant_for_task, override_provider, warehouse_for_task, product_for_task):
    from types import SimpleNamespace
    override_provider("inventory", "get_balances", lambda scope, **kw: [
        SimpleNamespace(
            warehouse_id=warehouse_for_task.pk, product_id=product_for_task.pk, category_id=None,
            quantity_on_hand=50, quantity_reserved=5, opening_quantity=40,
            stock_in_quantity=15, stock_out_quantity=5, unit_cost=None, movement_count=3,
        ),
    ])
    override_provider("tenants", "get_tenant_settings", lambda scope: [])
    result = rollup_daily_stock.apply(args=(str(tenant_for_task.pk), "2026-01-15", "2026-01-15"))
    payload = result.result
    assert payload["rows"] == 1
    assert payload["start_date"] == "2026-01-15"
    assert payload["end_date"] == "2026-01-15"
    assert DailyStockSnapshot.objects.filter(tenant=tenant_for_task, snapshot_date=date(2026, 1, 15)).count() == 1


def test_rollup_daily_stock_uses_default_window_when_dates_missing(tenant_for_task, override_provider):
    override_provider("inventory", "get_balances", lambda scope, **kw: [])
    override_provider("tenants", "get_tenant_settings", lambda scope: [])
    result = rollup_daily_stock.apply(args=(str(tenant_for_task.pk),))
    payload = result.result
    today = current_date_window(days=1)[0].isoformat()
    assert payload["start_date"] == today
    assert payload["end_date"] == today


def test_rollup_daily_stock_unknown_tenant_returns_error(db):
    result = rollup_daily_stock.apply(args=("999999999",))
    payload = result.result
    assert "error" in payload or payload.get("rows") == 0


def test_rollup_daily_stock_inactive_tenant_refuses(db, inactive_tenant, override_provider):
    override_provider("inventory", "get_balances", lambda scope, **kw: [])
    override_provider("tenants", "get_tenant_settings", lambda scope: [])
    result = rollup_daily_stock.apply(args=(str(inactive_tenant.pk),))
    payload = result.result
    assert payload.get("rows", 0) == 0


def test_resolve_scope_for_tenant_requires_active_tenant(db, inactive_tenant):
    from apps.reporting.exceptions import ReportingTenantRequired
    with pytest.raises(ReportingTenantRequired):
        resolve_scope_for_tenant(inactive_tenant.pk)


def test_resolve_scope_for_tenant_missing_tenant(db):
    from apps.reporting.exceptions import ReportingTenantRequired
    with pytest.raises(ReportingTenantRequired):
        resolve_scope_for_tenant(999999999)


def test_resolve_scope_for_tenant_returns_scope(tenant_for_task):
    scope = resolve_scope_for_tenant(tenant_for_task.pk)
    assert scope.tenant_id == tenant_for_task.pk
    assert scope.timezone_name == "UTC"