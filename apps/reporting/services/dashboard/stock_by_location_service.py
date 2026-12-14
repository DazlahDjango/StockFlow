# apps/reporting/services/dashboard/stock_by_location_service.py
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import inventory as inventory_data
from apps.reporting.services.data import warehouse as warehouse_data

__all__ = ["build"]


def build(scope):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.dashboard.view")
    totals = inventory_data.get_balances_by_warehouse(scope)
    warehouses = {w.id: w for w in warehouse_data.get_warehouses(scope)}
    total_on_hand = sum(float(row.get("total_on_hand") or 0) for row in totals)
    rows = []
    for row in totals:
        warehouse_id = row.get("warehouse_id")
        qty = float(row.get("total_on_hand") or 0)
        rows.append({
            "warehouse_id": str(warehouse_id) if warehouse_id else None,
            "warehouse_name": warehouses[warehouse_id].name if warehouse_id in warehouses else "",
            "total_on_hand": str(row.get("total_on_hand") or 0),
            "total_reserved": str(row.get("total_reserved") or 0),
            "share_pct": round((qty / total_on_hand) * 100, 2) if total_on_hand else 0.0,
        })
    rows.sort(key=lambda r: float(r["total_on_hand"]), reverse=True)
    return {"rows": rows}