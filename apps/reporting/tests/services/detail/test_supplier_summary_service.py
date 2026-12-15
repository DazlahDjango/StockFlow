# apps/reporting/tests/services/detail/test_supplier_summary_service.py
from apps.reporting.services.detail import supplier_summary_service

__all__ = []


def test_summary_returns_all_keys(scope, override_provider):
    override_provider("suppliers", "get_suppliers_summary", lambda scope, **kw: {"total": 0})
    override_provider("suppliers", "get_documents_summary", lambda scope, **kw: {"total": 0})
    override_provider("suppliers", "get_quotas_summary", lambda scope, **kw: {"total": 0})
    override_provider("suppliers", "get_audit_summary", lambda scope, **kw: {"total": 0})
    override_provider("suppliers", "get_lifecycle_events", lambda scope, **kw: [])
    data = supplier_summary_service.summary(scope, days=30)
    assert set(data.keys()) == {"suppliers", "documents", "quotas", "audit", "lifecycle"}


def test_performance_returns_all_keys(scope, override_provider):
    override_provider("procurement", "get_supplier_lead_time", lambda scope, **kw: [])
    override_provider("procurement", "get_supplier_fulfillment_rate", lambda scope, **kw: {"total_orders": 0, "fulfilled_orders": 0, "fulfillment_rate_pct": 0.0})
    override_provider("procurement", "get_supplier_performance_summary", lambda scope, **kw: [])
    override_provider("procurement", "get_supplier_references_summary", lambda scope, **kw: {"total": 0})
    data = supplier_summary_service.performance(scope, days=90, limit=10)
    assert set(data.keys()) == {"lead_time", "fulfillment_rate", "performance", "references"}