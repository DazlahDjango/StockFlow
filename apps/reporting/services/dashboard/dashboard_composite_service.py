# apps/reporting/services/dashboard/dashboard_composite_service.py
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.dashboard import (
    inventory_overview_service,
    kpi_service,
    low_stock_service,
    purchase_order_summary_service,
    recent_activity_service,
    stock_by_category_service,
    stock_by_location_service,
    stock_summary_service,
    top_moving_service,
    warehouse_utilization_service,
)

__all__ = ["build"]


def build(scope, *, days=30, low_stock_threshold=0, top_moving_limit=10, activity_limit=20):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.dashboard.view")
    return {
        "kpi": kpi_service.build(scope, days=days),
        "inventory_overview": inventory_overview_service.build(scope, days=days),
        "stock_by_location": stock_by_location_service.build(scope),
        "stock_by_category": stock_by_category_service.build(scope),
        "low_stock": low_stock_service.build(scope, threshold=low_stock_threshold),
        "top_moving": top_moving_service.build(scope, days=days, limit=top_moving_limit),
        "purchase_order_summary": purchase_order_summary_service.build(scope, days=days),
        "stock_summary": stock_summary_service.build(scope, days=days),
        "recent_activity": recent_activity_service.build(scope, limit=activity_limit),
        "warehouse_utilization": warehouse_utilization_service.build(scope),
    }