# apps/reporting/services/detail/supplier_summary_service.py
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import procurement as procurement_data
from apps.reporting.services.data import suppliers as suppliers_data

__all__ = ["build", "summary", "performance"]


def build(scope, *, status=None, supplier_type=None, risk_level=None):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.suppliers.view")
    return suppliers_data.get_suppliers(scope, status=status, supplier_type=supplier_type, risk_level=risk_level)


def summary(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.suppliers.view")
    return {
        "suppliers": suppliers_data.get_suppliers_summary(scope, days=days),
        "documents": suppliers_data.get_documents_summary(scope, days=days),
        "quotas": suppliers_data.get_quotas_summary(scope),
        "audit": suppliers_data.get_audit_summary(scope, days=days),
        "lifecycle": suppliers_data.get_lifecycle_events(scope, days=days),
    }


def performance(scope, *, days=90, limit=10):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.suppliers.view")
    return {
        "lead_time": procurement_data.get_supplier_lead_time(scope, days=days, limit=limit),
        "fulfillment_rate": procurement_data.get_supplier_fulfillment_rate(scope, days=days),
        "performance": procurement_data.get_supplier_performance_summary(scope, days=days, limit=limit),
        "references": procurement_data.get_supplier_references_summary(scope, days=days),
    }