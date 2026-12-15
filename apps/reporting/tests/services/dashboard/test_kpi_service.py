# apps/reporting/tests/services/dashboard/test_kpi_service.py
from apps.reporting.services.dashboard import kpi_service

__all__ = []


def test_kpi_returns_expected_keys(scope):
    data = kpi_service.build(scope, days=30)
    assert set(data.keys()) == {
        "total_inventory_value", "total_products", "total_stock_units",
        "low_stock_items", "pending_purchase_orders", "stockout_items", "window_days",
    }


def test_kpi_window_days_matches_param(scope):
    assert kpi_service.build(scope, days=7)["window_days"] == 7
    assert kpi_service.build(scope, days=90)["window_days"] == 90


def test_kpi_total_products_from_catalog(scope, override_provider):
    override_provider("catalog", "get_products_summary", lambda scope, **kw: {"total": 42})
    assert kpi_service.build(scope)["total_products"] == 42


def test_kpi_stock_units_from_inventory(scope, override_provider):
    override_provider("inventory", "get_balances_summary", lambda scope, **kw: {
        "total_balances": 10, "with_stock": 8, "out_of_stock": 2,
        "total_on_hand": "150", "total_reserved": "20", "total_available": "130",
    })
    assert kpi_service.build(scope)["total_stock_units"] == "150"
    assert kpi_service.build(scope)["stockout_items"] == 2


def test_kpi_pending_purchase_orders_sums_approved_and_partial(scope, override_provider):
    override_provider("procurement", "get_purchase_orders_summary", lambda scope, **kw: {
        "approved": 3, "partially_received": 2, "total": 10,
    })
    assert kpi_service.build(scope)["pending_purchase_orders"] == 5


def test_kpi_low_stock_items_counted(scope, override_provider):
    override_provider("inventory", "get_low_stock_balances", lambda scope, **kw: [1, 2, 3])
    assert kpi_service.build(scope)["low_stock_items"] == 3