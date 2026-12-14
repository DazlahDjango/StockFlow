# apps/reporting/services/dashboard/stock_summary_service.py
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import inventory as inventory_data

__all__ = ["build"]


def build(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.dashboard.view")
    movements = inventory_data.get_movements_summary(scope, days=days)
    balances = inventory_data.get_balances_summary(scope)
    available = inventory_data.get_available_vs_reserved(scope)
    return {
        "stock_in": movements.get("inbound_quantity", "0"),
        "stock_out": movements.get("outbound_quantity", "0"),
        "net_change": str(float(movements.get("inbound_quantity", 0)) - float(movements.get("outbound_quantity", 0))),
        "total_stock_value": None,
        "total_on_hand": balances.get("total_on_hand", "0"),
        "total_reserved": balances.get("total_reserved", "0"),
        "total_available": available.get("total_available", "0"),
        "reservation_rate_pct": available.get("reservation_rate_pct", 0.0),
        "days": days,
    }