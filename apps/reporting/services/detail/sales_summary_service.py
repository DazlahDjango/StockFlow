# apps/reporting/services/detail/sales_summary_service.py
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import sales as sales_data

__all__ = ["build", "summary", "pipeline"]


def build(scope, *, status=None, priority=None, source=None, customer_id=None, days=None):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.sales.view")
    return sales_data.get_orders(scope, status=status, priority=priority, source=source, customer_id=customer_id, days=days)


def summary(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.sales.view")
    return {
        "orders": sales_data.get_orders_summary(scope, days=days),
        "approvals": sales_data.get_approvals_summary(scope, days=days),
        "cancellations": sales_data.get_cancellations_summary(scope, days=days),
        "reservations": sales_data.get_reservations_summary(scope, days=days),
        "fulfilments": sales_data.get_fulfilments_summary(scope, days=days),
        "dispatches": sales_data.get_dispatches_summary(scope, days=days),
        "returns": sales_data.get_returns_summary(scope, days=days),
        "customers": sales_data.get_customers_summary(scope, days=days),
    }


def pipeline(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.sales.view")
    return {
        "orders_by_status": sales_data.get_orders_by_status(scope, days=days),
        "fulfilments_by_status": sales_data.get_fulfilments_by_status(scope, days=days),
        "dispatches_by_status": sales_data.get_dispatches_by_status(scope, days=days),
        "returns_by_status": sales_data.get_returns_by_status(scope, days=days),
        "reservations_by_status": sales_data.get_reservations_by_status(scope),
    }