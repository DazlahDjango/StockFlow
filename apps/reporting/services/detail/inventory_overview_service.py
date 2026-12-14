# apps/reporting/services/detail/inventory_overview_service.py
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import inventory as inventory_data

__all__ = ["build", "overview", "variance", "reconciliation"]


def build(scope, *, product_id=None, warehouse_id=None, has_stock=None):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.inventory.view")
    return inventory_data.get_balances(scope, product_id=product_id, warehouse_id=warehouse_id, has_stock=has_stock)


def overview(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.inventory.view")
    return inventory_data.get_inventory_overview_summary(scope, days=days)


def variance(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.inventory.view")
    return {
        "summary": inventory_data.get_variance_summary(scope, days=days),
        "by_product": inventory_data.get_variance_by_product(scope, days=days),
    }


def reconciliation(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.inventory.view")
    return {
        "reports": inventory_data.get_reconciliation_reports(scope, days=days),
        "drift": inventory_data.get_reconciliation_drift_count(scope, days=days),
    }