# apps/reporting/tests/data/test_inventory_provider.py
import pytest

from apps.reporting.services.data import inventory

__all__ = []


def test_get_balances_returns_only_own_tenant(data_scope, data_stock_balance, data_other_stock_balance):
    result = list(inventory.get_balances(data_scope))
    ids = {b.pk for b in result}
    assert data_stock_balance.pk in ids
    assert data_other_stock_balance.pk not in ids


def test_get_balances_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    assert list(inventory.get_balances(empty_scope)) == []


def test_get_balances_summary(data_scope, data_stock_balance):
    result = inventory.get_balances_summary(data_scope)
    assert result["total_balances"] >= 1
    assert float(result["total_on_hand"]) >= 100
    assert float(result["total_reserved"]) >= 10


def test_get_balances_summary_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    result = inventory.get_balances_summary(empty_scope)
    assert result["total_balances"] == 0


def test_scope_warehouse_ids_filters_balances(data_scope, data_warehouse, data_second_warehouse, data_stock_balance):
    from apps.inventory.models import StockBalance
    StockBalance.objects.create(
        tenant=data_scope.tenant, warehouse=data_second_warehouse,
        product=data_stock_balance.product, quantity_on_hand=50, quantity_reserved=0,
    )
    scoped = data_scope.with_warehouses([data_warehouse.pk])
    result = list(inventory.get_balances(scoped))
    warehouse_ids = {b.warehouse_id for b in result}
    assert warehouse_ids == {data_warehouse.pk}


def test_get_available_vs_reserved(data_scope, data_stock_balance):
    result = inventory.get_available_vs_reserved(data_scope)
    assert result["total_on_hand"]
    assert result["total_reserved"]
    assert result["total_available"]
    assert "reservation_rate_pct" in result


def test_get_movements_summary_shape(data_scope):
    result = inventory.get_movements_summary(data_scope, days=30)
    assert "total" in result
    assert "inbound_count" in result
    assert "outbound_count" in result


def test_get_movements_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    assert list(inventory.get_movements(empty_scope)) == []