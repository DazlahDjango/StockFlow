# apps/reporting/tests/services/detail/test_movement_history_service.py
from apps.reporting.services.detail import movement_history_service

__all__ = []


def test_build_returns_queryset(scope, override_provider):
    override_provider("inventory", "get_movements", lambda scope, **kw: [])
    result = movement_history_service.build(scope, days=30)
    assert result == []


def test_build_passes_filters(scope, override_provider):
    captured = {}

    def fake(scope, **kw):
        captured.update(kw)
        return []
    override_provider("inventory", "get_movements", fake)
    movement_history_service.build(scope, product_id=1, warehouse_id=2, movement_type="issue", days=7)
    assert captured["product_id"] == 1
    assert captured["warehouse_id"] == 2
    assert captured["movement_type"] == "issue"
    assert captured["days"] == 7


def test_summary_returns_all_keys(scope, override_provider):
    override_provider("inventory", "get_movements_summary", lambda scope, **kw: {"total": 0, "inbound_count": 0, "outbound_count": 0, "neutral_count": 0, "inbound_quantity": "0", "outbound_quantity": "0"})
    override_provider("inventory", "get_movements_by_type", lambda scope, **kw: [])
    override_provider("inventory", "get_movements_by_direction", lambda scope, **kw: [])
    override_provider("inventory", "get_movements_by_reference_type", lambda scope, **kw: [])
    override_provider("inventory", "get_movements_by_reason", lambda scope, **kw: [])
    override_provider("inventory", "get_movement_volume_by_day", lambda scope, **kw: [])
    override_provider("inventory", "get_movement_volume_by_warehouse", lambda scope, **kw: [])
    data = movement_history_service.summary(scope, days=30)
    assert set(data.keys()) == {
        "movements", "by_type", "by_direction", "by_reference_type",
        "by_reason", "volume_by_day", "volume_by_warehouse",
    }