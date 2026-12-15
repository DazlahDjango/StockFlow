# apps/reporting/tests/services/detail/test_inventory_overview_service.py
from apps.reporting.services.detail import inventory_overview_service

__all__ = []


def test_overview_delegates(scope, override_provider):
    override_provider("inventory", "get_inventory_overview_summary", lambda scope, **kw: {"balances": {}})
    data = inventory_overview_service.overview(scope, days=30)
    assert "balances" in data


def test_variance_returns_all_keys(scope, override_provider):
    override_provider("inventory", "get_variance_summary", lambda scope, **kw: {"total_lines": 0})
    override_provider("inventory", "get_variance_by_product", lambda scope, **kw: [])
    data = inventory_overview_service.variance(scope, days=30)
    assert set(data.keys()) == {"summary", "by_product"}


def test_reconciliation_returns_all_keys(scope, override_provider):
    override_provider("inventory", "get_reconciliation_reports", lambda scope, **kw: [])
    override_provider("inventory", "get_reconciliation_drift_count", lambda scope, **kw: {"total_reports": 0, "reports_with_drift": 0})
    data = inventory_overview_service.reconciliation(scope, days=30)
    assert set(data.keys()) == {"reports", "drift"}