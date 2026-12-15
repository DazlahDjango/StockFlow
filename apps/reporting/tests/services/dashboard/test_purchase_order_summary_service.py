# apps/reporting/tests/services/dashboard/test_purchase_order_summary_service.py
from apps.reporting.services.dashboard import purchase_order_summary_service

__all__ = []


def test_po_summary_segments(scope, override_provider):
    override_provider("procurement", "get_purchase_orders_by_status", lambda scope, **kw: [
        {"status": "approved", "count": 30},
        {"status": "partially_received", "count": 10},
    ])
    data = purchase_order_summary_service.build(scope, days=30)
    assert data["total"] == 40
    segments = {s["status"]: s for s in data["segments"]}
    assert segments["approved"]["pct"] == 75.0
    assert segments["partially_received"]["pct"] == 25.0


def test_po_summary_empty(scope, override_provider):
    override_provider("procurement", "get_purchase_orders_by_status", lambda scope, **kw: [])
    data = purchase_order_summary_service.build(scope)
    assert data["total"] == 0
    assert data["segments"] == []