# apps/reporting/tests/services/snapshot/test_daily_stock_snapshot.py
from datetime import date

import pytest

from apps.reporting.models import DailyStockSnapshot
from apps.reporting.services.snapshot import daily_stock_snapshot
from apps.reporting.tests.factories import DailyStockSnapshotFactory

__all__ = []


def test_upsert_creates_rows_for_each_balance(
    scope, reporting_warehouse, reporting_product, reporting_second_product, override_provider
):
    from types import SimpleNamespace
    balance_a = SimpleNamespace(
        warehouse_id=reporting_warehouse.pk,
        product_id=reporting_product.pk,
        category_id=None,
        quantity_on_hand=10,
        quantity_reserved=2,
        opening_quantity=8,
        stock_in_quantity=5,
        stock_out_quantity=3,
        unit_cost=None,
        movement_count=4,
    )
    balance_b = SimpleNamespace(
        warehouse_id=reporting_warehouse.pk,
        product_id=reporting_second_product.pk,
        category_id=None,
        quantity_on_hand=20,
        quantity_reserved=0,
        opening_quantity=20,
        stock_in_quantity=0,
        stock_out_quantity=0,
        unit_cost=None,
        movement_count=0,
    )
    override_provider("inventory", "get_balances", lambda scope, **kw: [balance_a, balance_b])
    override_provider("tenants", "get_tenant_settings", lambda scope: [])
    today = date(2026, 1, 15)
    count = daily_stock_snapshot.upsert_for_tenant(scope, today, actor=scope.actor)
    assert count == 2
    rows = DailyStockSnapshot.objects.for_scope(scope).filter(snapshot_date=today)
    assert rows.count() == 2
    product_1_row = rows.get(product_id=reporting_product.pk)
    assert product_1_row.closing_quantity == 10
    assert product_1_row.reserved_quantity == 2
    assert product_1_row.available_quantity == 8


def test_upsert_is_idempotent_across_runs(scope, reporting_warehouse, reporting_product, override_provider):
    from types import SimpleNamespace
    balance = SimpleNamespace(
        warehouse_id=reporting_warehouse.pk, product_id=reporting_product.pk, category_id=None,
        quantity_on_hand=10, quantity_reserved=0, opening_quantity=10,
        stock_in_quantity=0, stock_out_quantity=0, unit_cost=None, movement_count=0,
    )
    override_provider("inventory", "get_balances", lambda scope, **kw: [balance])
    override_provider("tenants", "get_tenant_settings", lambda scope: [])
    today = date(2026, 1, 15)
    first = daily_stock_snapshot.upsert_for_tenant(scope, today, actor=scope.actor)
    balance.quantity_on_hand = 15
    override_provider("inventory", "get_balances", lambda scope, **kw: [balance])
    second = daily_stock_snapshot.upsert_for_tenant(scope, today, actor=scope.actor)
    assert first == 1
    assert second == 1
    snapshot = DailyStockSnapshot.objects.for_scope(scope).get(snapshot_date=today)
    assert snapshot.closing_quantity == 15


def test_upsert_empty_provider_returns_zero(scope, override_provider):
    override_provider("inventory", "get_balances", lambda scope, **kw: [])
    override_provider("tenants", "get_tenant_settings", lambda scope: [])
    today = date(2026, 1, 15)
    count = daily_stock_snapshot.upsert_for_tenant(scope, today, actor=scope.actor)
    assert count == 0
    assert DailyStockSnapshot.objects.for_scope(scope).filter(snapshot_date=today).count() == 0


def test_build_range_handles_multiple_days(scope, reporting_warehouse, reporting_product, override_provider):
    from types import SimpleNamespace
    balance = SimpleNamespace(
        warehouse_id=reporting_warehouse.pk, product_id=reporting_product.pk, category_id=None,
        quantity_on_hand=10, quantity_reserved=0, opening_quantity=10,
        stock_in_quantity=0, stock_out_quantity=0, unit_cost=None, movement_count=0,
    )
    override_provider("inventory", "get_balances", lambda scope, **kw: [balance])
    override_provider("tenants", "get_tenant_settings", lambda scope: [])
    count = daily_stock_snapshot.build_range(scope, date(2026, 1, 1), date(2026, 1, 3), actor=scope.actor)
    assert count == 3
    assert DailyStockSnapshot.objects.for_scope(scope).count() == 3


def test_build_range_inverted_dates_raises(scope):
    with pytest.raises(Exception):
        daily_stock_snapshot.build_range(scope, date(2026, 1, 10), date(2026, 1, 1), actor=scope.actor)


def test_latest_for_scope_returns_ordered(scope, tenant, reporting_warehouse, reporting_product):
    from datetime import timedelta
    today = date(2026, 1, 15)
    DailyStockSnapshotFactory(
        tenant=tenant, warehouse=reporting_warehouse, product=reporting_product,
        snapshot_date=today - timedelta(days=2),
    )
    DailyStockSnapshotFactory(
        tenant=tenant, warehouse=reporting_warehouse, product=reporting_product, snapshot_date=today
    )
    DailyStockSnapshotFactory(
        tenant=tenant, warehouse=reporting_warehouse, product=reporting_product,
        snapshot_date=today - timedelta(days=1),
    )
    rows = list(daily_stock_snapshot.latest_for_scope(scope))
    assert len(rows) == 3
    assert rows[0].snapshot_date == today


def test_delete_for_date_removes_rows(
    scope, tenant, reporting_warehouse, reporting_product, reporting_second_product
):
    today = date(2026, 1, 15)
    DailyStockSnapshotFactory(
        tenant=tenant, warehouse=reporting_warehouse, product=reporting_product, snapshot_date=today
    )
    DailyStockSnapshotFactory(
        tenant=tenant, warehouse=reporting_warehouse, product=reporting_second_product,
        snapshot_date=today,
    )
    assert DailyStockSnapshot.objects.for_scope(scope).filter(snapshot_date=today).count() == 2
    deleted = daily_stock_snapshot.delete_for_date(scope, today, actor=scope.actor)
    assert deleted == 2
    assert DailyStockSnapshot.objects.for_scope(scope).filter(snapshot_date=today).count() == 0