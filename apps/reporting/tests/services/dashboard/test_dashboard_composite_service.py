# apps/reporting/tests/services/dashboard/test_dashboard_composite_service.py
from apps.reporting.services.dashboard import dashboard_composite_service

__all__ = []


def test_composite_returns_all_panels(scope):
    data = dashboard_composite_service.build(scope, days=30)
    assert set(data.keys()) == {
        "kpi", "inventory_overview", "stock_by_location", "stock_by_category",
        "low_stock", "top_moving", "purchase_order_summary", "stock_summary",
        "recent_activity", "warehouse_utilization",
    }


def test_composite_passes_days_to_panels(scope, override_provider):
    override_provider("inventory", "get_movements_summary", lambda scope, **kw: {
        "inbound_quantity": "10", "outbound_quantity": "5",
    })
    override_provider("inventory", "get_balances_summary", lambda scope, **kw: {
        "total_balances": 0, "with_stock": 0, "out_of_stock": 0,
        "total_on_hand": "5", "total_reserved": "0", "total_available": "5",
    })
    override_provider("inventory", "get_available_vs_reserved", lambda scope, **kw: {
        "total_available": "5", "reservation_rate_pct": 0.0,
    })
    data = dashboard_composite_service.build(scope, days=7)
    assert data["stock_summary"]["days"] == 7
    assert data["kpi"]["window_days"] == 7