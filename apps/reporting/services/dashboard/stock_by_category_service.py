# apps/reporting/services/dashboard/stock_by_category_service.py
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import catalog as catalog_data
from apps.reporting.services.data import inventory as inventory_data

__all__ = ["build"]


def build(scope):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.dashboard.view")
    balances = inventory_data.get_balances(scope)
    products = {p.id: p for p in catalog_data.get_products(scope)}
    buckets = {}
    total = 0
    for balance in balances:
        product = products.get(getattr(balance, "product_id", None))
        category_id = getattr(product, "category_id", None) if product else None
        category_name = getattr(getattr(product, "category", None), "name", "") if product else ""
        qty = float(getattr(balance, "quantity_on_hand", 0) or 0)
        bucket = buckets.setdefault(category_id, {"category_id": str(category_id) if category_id else None, "category_name": category_name or "Uncategorized", "quantity": 0.0})
        bucket["quantity"] += qty
        total += qty
    rows = []
    for bucket in buckets.values():
        rows.append({
            "category_id": bucket["category_id"],
            "category_name": bucket["category_name"],
            "quantity": str(bucket["quantity"]),
            "share_pct": round((bucket["quantity"] / total) * 100, 2) if total else 0.0,
        })
    rows.sort(key=lambda r: float(r["quantity"]), reverse=True)
    return {"rows": rows, "total": str(total)}