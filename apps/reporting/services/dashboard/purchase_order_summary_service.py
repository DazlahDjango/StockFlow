# apps/reporting/services/dashboard/purchase_order_summary_service.py
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import procurement as procurement_data

__all__ = ["build"]


def build(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.dashboard.view")
    rows = procurement_data.get_purchase_orders_by_status(scope)
    total = sum(row.get("count") or 0 for row in rows)
    segments = []
    for row in rows:
        status = row.get("status") or ""
        count = row.get("count") or 0
        segments.append({
            "status": status,
            "count": count,
            "pct": round((count / total) * 100, 2) if total else 0.0,
        })
    return {"total": total, "segments": segments, "days": days}