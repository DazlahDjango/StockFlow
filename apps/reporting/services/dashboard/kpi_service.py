# apps/reporting/services/dashboard/kpi_service.py
from django.db.models import QuerySet

from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import catalog as catalog_data
from apps.reporting.services.data import inventory as inventory_data
from apps.reporting.services.data import procurement as procurement_data

__all__ = ["build"]


def build(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.dashboard.view")
    balances = inventory_data.get_balances_summary(scope)
    products = catalog_data.get_products_summary(scope)
    orders = procurement_data.get_purchase_orders_summary(scope, days=days)
    low_stock = inventory_data.get_low_stock_balances(scope, threshold=0)
    low_stock_count = low_stock.count() if isinstance(low_stock, QuerySet) else len(list(low_stock))
    out_of_stock = inventory_data.get_balances_summary(scope).get("out_of_stock", 0)
    return {
        "total_inventory_value": None,
        "total_products": products.get("total", 0),
        "total_stock_units": balances.get("total_on_hand", "0"),
        "low_stock_items": low_stock_count,
        "pending_purchase_orders": orders.get("approved", 0) + orders.get("partially_received", 0),
        "stockout_items": out_of_stock,
        "window_days": days,
    }