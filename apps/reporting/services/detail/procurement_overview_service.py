# apps/reporting/services/detail/procurement_overview_service.py
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import procurement as procurement_data

__all__ = ["build", "overview", "pipeline", "health", "bottlenecks", "cycle_time"]


def build(scope, *, status=None, priority=None, supplier=None, search=None):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.procurement.view")
    return procurement_data.get_purchase_orders(scope, status=status, priority=priority, supplier=supplier, search=search)


def overview(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.procurement.view")
    return procurement_data.get_procurement_dashboard_data(scope, days=days)


def pipeline(scope):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.procurement.view")
    return procurement_data.get_procurement_pipeline(scope)


def health(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.procurement.view")
    return procurement_data.get_procurement_health(scope, days=days)


def bottlenecks(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.procurement.view")
    return procurement_data.get_procurement_bottlenecks(scope, days=days)


def cycle_time(scope, *, days=90):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.procurement.view")
    return {
        "procurement": procurement_data.get_procurement_cycle_time(scope, days=days),
        "approval": procurement_data.get_approval_cycle_time(scope, days=days),
        "lead_time": procurement_data.get_purchase_orders_lead_time(scope, days=days),
    }