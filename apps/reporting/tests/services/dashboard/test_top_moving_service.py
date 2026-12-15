# apps/reporting/tests/services/dashboard/test_top_moving_service.py
from types import SimpleNamespace

from apps.reporting.services.dashboard import top_moving_service

__all__ = []


def test_top_moving_ranks_rows(scope, override_provider):
    override_provider("inventory", "get_movement_volume_by_product", lambda scope, **kw: [
        {"product_id": 1, "total_quantity": 100, "count": 20},
        {"product_id": 2, "total_quantity": 60, "count": 10},
    ])
    override_provider("catalog", "get_products", lambda scope, **kw: [
        SimpleNamespace(id=1, name="Widget", sku="W-001"),
        SimpleNamespace(id=2, name="Gadget", sku="G-002"),
    ])
    data = top_moving_service.build(scope, days=30, limit=10)
    assert len(data["rows"]) == 2
    assert data["rows"][0]["rank"] == 1
    assert data["rows"][0]["units_moved"] == "100"
    assert data["rows"][1]["rank"] == 2


def test_top_moving_empty(scope, override_provider):
    override_provider("inventory", "get_movement_volume_by_product", lambda scope, **kw: [])
    override_provider("catalog", "get_products", lambda scope, **kw: [])
    data = top_moving_service.build(scope)
    assert data["rows"] == []