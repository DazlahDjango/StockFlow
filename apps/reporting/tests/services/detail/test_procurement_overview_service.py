# apps/reporting/tests/services/detail/test_procurement_overview_service.py
from apps.reporting.services.detail import procurement_overview_service

__all__ = []


def test_overview_delegates(scope, override_provider):
    override_provider("procurement", "get_procurement_dashboard_data", lambda scope, **kw: {
        "overview": {}, "pipeline": {}, "health": {},
    })
    data = procurement_overview_service.overview(scope, days=30)
    assert set(data.keys()) == {"overview", "pipeline", "health"}


def test_health_delegates(scope, override_provider):
    override_provider("procurement", "get_procurement_health", lambda scope, **kw: {
        "overdue_orders": 3, "pending_approvals": 5,
    })
    data = procurement_overview_service.health(scope, days=30)
    assert data["overdue_orders"] == 3


def test_cycle_time_returns_all_keys(scope, override_provider):
    override_provider("procurement", "get_procurement_cycle_time", lambda scope, **kw: {"orders": 0})
    override_provider("procurement", "get_approval_cycle_time", lambda scope, **kw: {"approvals": 0})
    override_provider("procurement", "get_purchase_orders_lead_time", lambda scope, **kw: {"orders": 0})
    data = procurement_overview_service.cycle_time(scope, days=90)
    assert set(data.keys()) == {"procurement", "approval", "lead_time"}


def test_bottlenecks_delegates(scope, override_provider):
    override_provider("procurement", "get_procurement_bottlenecks", lambda scope, **kw: {
        "overdue_orders": 0,
    })
    data = procurement_overview_service.bottlenecks(scope, days=30)
    assert "overdue_orders" in data