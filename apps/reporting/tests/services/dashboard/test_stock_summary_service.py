# apps/reporting/tests/services/dashboard/test_stock_summary_service.py
from apps.reporting.services.dashboard import stock_summary_service

__all__ = []


def test_stock_summary_computes_net_change(scope, override_provider):
    override_provider("inventory", "get_movements_summary", lambda scope, **kw: {
        "inbound_quantity": "80", "outbound_quantity": "60",
    })
    override_provider("inventory", "get_balances_summary", lambda scope, **kw: {
        "total_on_hand": "150", "total_reserved": "20",
    })
    override_provider("inventory", "get_available_vs_reserved", lambda scope, **kw: {
        "total_available": "130", "reservation_rate_pct": 13.33,
    })
    data = stock_summary_service.build(scope, days=30)
    assert data["stock_in"] == "80"
    assert data["stock_out"] == "60"
    assert data["net_change"] == "20.0"
    assert data["total_on_hand"] == "150"
    assert data["total_available"] == "130"


def test_stock_summary_zero_movement(scope, override_provider):
    override_provider("inventory", "get_movements_summary", lambda scope, **kw: {
        "inbound_quantity": "0", "outbound_quantity": "0",
    })
    override_provider("inventory", "get_balances_summary", lambda scope, **kw: {
        "total_on_hand": "0", "total_reserved": "0",
    })
    override_provider("inventory", "get_available_vs_reserved", lambda scope, **kw: {
        "total_available": "0", "reservation_rate_pct": 0.0,
    })
    data = stock_summary_service.build(scope)
    assert data["net_change"] == "0.0"