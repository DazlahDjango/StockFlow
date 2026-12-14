# apps/reporting/services/dashboard/low_stock_service.py
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import catalog as catalog_data
from apps.reporting.services.data import inventory as inventory_data
from apps.reporting.services.data import warehouse as warehouse_data

__all__ = ["build"]


def build(scope, *, threshold=0, limit=50):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.dashboard.view")
    balances = inventory_data.get_low_stock_balances(scope, threshold=threshold)
    products = {p.id: p for p in catalog_data.get_products(scope)}
    warehouses = {w.id: w for w in warehouse_data.get_warehouses(scope)}
    rows = []
    for balance in list(balances)[:limit]:
        product = products.get(getattr(balance, "product_id", None))
        warehouse = warehouses.get(getattr(balance, "warehouse_id", None))
        rows.append({
            "product_id": str(balance.product_id),
            "product_name": getattr(product, "name", "") if product else "",
            "sku": getattr(product, "sku", "") if product else "",
            "warehouse_id": str(balance.warehouse_id),
            "warehouse_name": getattr(warehouse, "name", "") if warehouse else "",
            "current_quantity": str(getattr(balance, "quantity_on_hand", 0) or 0),
            "reorder_threshold": str(threshold),
        })
    return {"threshold": threshold, "rows": rows}