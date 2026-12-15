# apps/reporting/tests/services/dashboard/test_stock_by_location_service.py
from types import SimpleNamespace

from apps.reporting.services.dashboard import stock_by_location_service

__all__ = []


def test_stock_by_location_joins_warehouse_names(scope, reporting_warehouse, override_provider):
    override_provider("inventory", "get_balances_by_warehouse", lambda scope, **kw: [
        {"warehouse_id": reporting_warehouse.pk, "count": 1, "total_on_hand": "100", "total_reserved": "10"},
    ])
    override_provider("warehouse", "get_warehouses", lambda scope, **kw: [reporting_warehouse])
    data = stock_by_location_service.build(scope)
    assert len(data["rows"]) == 1
    row = data["rows"][0]
    assert row["warehouse_name"] == reporting_warehouse.name
    assert row["total_on_hand"] == "100"
    assert row["share_pct"] == 100.0


def test_stock_by_location_computes_share(scope, reporting_warehouse, reporting_second_warehouse, override_provider):
    override_provider("inventory", "get_balances_by_warehouse", lambda scope, **kw: [
        {"warehouse_id": reporting_warehouse.pk, "count": 1, "total_on_hand": "75", "total_reserved": "0"},
        {"warehouse_id": reporting_second_warehouse.pk, "count": 1, "total_on_hand": "25", "total_reserved": "0"},
    ])
    override_provider("warehouse", "get_warehouses", lambda scope, **kw: [reporting_warehouse, reporting_second_warehouse])
    data = stock_by_location_service.build(scope)
    shares = {r["warehouse_id"]: r["share_pct"] for r in data["rows"]}
    assert shares[str(reporting_warehouse.pk)] == 75.0
    assert shares[str(reporting_second_warehouse.pk)] == 25.0


def test_stock_by_location_empty(scope, override_provider):
    override_provider("inventory", "get_balances_by_warehouse", lambda scope, **kw: [])
    override_provider("warehouse", "get_warehouses", lambda scope, **kw: [])
    data = stock_by_location_service.build(scope)
    assert data["rows"] == []