# apps/reporting/tests/services/dashboard/test_inventory_overview_service.py
from apps.reporting.services.dashboard import inventory_overview_service

__all__ = []


def test_inventory_overview_uses_snapshot_when_present(scope, override_provider):
    from datetime import date
    from types import SimpleNamespace
    snapshot = SimpleNamespace(
        snapshot_date=date(2026, 1, 15),
        warehouse_id=1, product_id=1,
        opening_quantity=10, stock_in_quantity=5,
        stock_out_quantity=3, closing_quantity=12,
    )
    class FakeQS:
        def count(self): return 1
        def order_by(self, *args, **kw): return self
        def __getitem__(self, sl): return [snapshot]
    override_provider("reporting", "get_daily_stock_snapshots", lambda scope, **kw: FakeQS())
    data = inventory_overview_service.build(scope, days=30)
    assert data["source"] == "snapshot"
    assert len(data["series"]) == 1
    assert data["series"][0]["closing"] == "12"


def test_inventory_overview_falls_back_to_live(scope, override_provider):
    from datetime import date
    from types import SimpleNamespace
    class FakeEmptyQS:
        def count(self): return 0
        def order_by(self, *args, **kw): return self
    override_provider("reporting", "get_daily_stock_snapshots", lambda scope, **kw: FakeEmptyQS())
    override_provider("inventory", "get_movement_volume_by_day", lambda scope, **kw: [
        {"bucket": date(2026, 1, 15), "inbound": 10, "outbound": 4},
    ])
    data = inventory_overview_service.build(scope, days=30)
    assert data["source"] == "live"
    assert len(data["series"]) == 1
    assert data["series"][0]["stock_in"] == "10"


def test_inventory_overview_empty_series(scope, override_provider):
    class FakeEmptyQS:
        def count(self): return 0
        def order_by(self, *args, **kw): return self
    override_provider("reporting", "get_daily_stock_snapshots", lambda scope, **kw: FakeEmptyQS())
    override_provider("inventory", "get_movement_volume_by_day", lambda scope, **kw: [])
    data = inventory_overview_service.build(scope)
    assert data["source"] == "live"
    assert data["series"] == []