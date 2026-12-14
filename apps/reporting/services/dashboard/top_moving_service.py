# apps/reporting/services/dashboard/top_moving_service.py
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import catalog as catalog_data
from apps.reporting.services.data import inventory as inventory_data

__all__ = ["build"]


def build(scope, *, days=30, limit=10):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.dashboard.view")
    rows = inventory_data.get_movement_volume_by_product(scope, days=days, limit=limit)
    products = {p.id: p for p in catalog_data.get_products(scope)}
    result = []
    for idx, row in enumerate(rows, start=1):
        product = products.get(row.get("product_id"))
        result.append({
            "rank": idx,
            "product_id": str(row.get("product_id")) if row.get("product_id") else None,
            "product_name": getattr(product, "name", "") if product else "",
            "sku": getattr(product, "sku", "") if product else "",
            "units_moved": str(row.get("total_quantity") or 0),
            "movement_count": row.get("count") or 0,
        })
    return {"days": days, "rows": result}