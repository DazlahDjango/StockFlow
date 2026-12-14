# apps/reporting/services/dashboard/warehouse_utilization_service.py
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import warehouse as warehouse_data

__all__ = ["build"]


def build(scope):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.dashboard.view")
    rows = warehouse_data.get_capacity_utilization(scope)
    return {"rows": rows}