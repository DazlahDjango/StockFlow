# apps/reporting/tests/services/detail/test_sales_summary_service.py
from apps.reporting.services.detail import sales_summary_service

__all__ = []


def test_summary_returns_all_keys(scope, override_provider):
    override_provider("sales", "get_orders_summary", lambda scope, **kw: {"order_count": 0})
    override_provider("sales", "get_approvals_summary", lambda scope, **kw: {"total": 0})
    override_provider("sales", "get_cancellations_summary", lambda scope, **kw: {"total": 0})
    override_provider("sales", "get_reservations_summary", lambda scope, **kw: {"total": 0})
    override_provider("sales", "get_fulfilments_summary", lambda scope, **kw: {"total": 0})
    override_provider("sales", "get_dispatches_summary", lambda scope, **kw: {"total": 0})
    override_provider("sales", "get_returns_summary", lambda scope, **kw: {"total": 0})
    override_provider("sales", "get_customers_summary", lambda scope, **kw: {"total": 0})
    data = sales_summary_service.summary(scope, days=30)
    assert set(data.keys()) == {
        "orders", "approvals", "cancellations", "reservations",
        "fulfilments", "dispatches", "returns", "customers",
    }


def test_pipeline_returns_all_keys(scope, override_provider):
    override_provider("sales", "get_orders_by_status", lambda scope, **kw: [])
    override_provider("sales", "get_fulfilments_by_status", lambda scope, **kw: [])
    override_provider("sales", "get_dispatches_by_status", lambda scope, **kw: [])
    override_provider("sales", "get_returns_by_status", lambda scope, **kw: [])
    override_provider("sales", "get_reservations_by_status", lambda scope, **kw: [])
    data = sales_summary_service.pipeline(scope, days=30)
    assert set(data.keys()) == {
        "orders_by_status", "fulfilments_by_status", "dispatches_by_status",
        "returns_by_status", "reservations_by_status",
    }


def test_build_passes_filters(scope, override_provider):
    captured = {}

    def fake(scope, **kw):
        captured.update(kw)
        return []
    override_provider("sales", "get_orders", fake)
    sales_summary_service.build(scope, status="confirmed", days=7)
    assert captured["status"] == "confirmed"
    assert captured["days"] == 7