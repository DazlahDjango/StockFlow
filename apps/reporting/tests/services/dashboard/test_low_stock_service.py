# apps/reporting/tests/services/dashboard/test_low_stock_service.py
from types import SimpleNamespace

from apps.reporting.services.dashboard import low_stock_service

__all__ = []


def test_low_stock_returns_rows(scope, reporting_warehouse, override_provider):
    override_provider("inventory", "get_low_stock_balances", lambda scope, **kw: [
        SimpleNamespace(product_id=1, warehouse_id=reporting_warehouse.pk, quantity_on_hand=3),
    ])
    override_provider("catalog", "get_products", lambda scope, **kw: [
        SimpleNamespace(id=1, name="Widget", sku="W-001"),
    ])
    override_provider("warehouse", "get_warehouses", lambda scope, **kw: [reporting_warehouse])
    data = low_stock_service.build(scope, threshold=5)
    assert data["threshold"] == 5
    assert len(data["rows"]) == 1
    assert data["rows"][0]["product_name"] == "Widget"
    assert data["rows"][0]["sku"] == "W-001"
    assert data["rows"][0]["reorder_threshold"] == "5"


def test_low_stock_respects_limit(scope, reporting_warehouse, override_provider):
    override_provider("inventory", "get_low_stock_balances", lambda scope, **kw: [
        SimpleNamespace(product_id=i, warehouse_id=reporting_warehouse.pk, quantity_on_hand=1) for i in range(100)
    ])
    override_provider("catalog", "get_products", lambda scope, **kw: [])
    override_provider("warehouse", "get_warehouses", lambda scope, **kw: [])
    data = low_stock_service.build(scope, limit=10)
    assert len(data["rows"]) == 10


def test_low_stock_empty(scope, override_provider):
    override_provider("inventory", "get_low_stock_balances", lambda scope, **kw: [])
    override_provider("catalog", "get_products", lambda scope, **kw: [])
    override_provider("warehouse", "get_warehouses", lambda scope, **kw: [])
    data = low_stock_service.build(scope)
    assert data["rows"] == []