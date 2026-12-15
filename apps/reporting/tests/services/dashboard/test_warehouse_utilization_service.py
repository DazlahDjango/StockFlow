# apps/reporting/tests/services/dashboard/test_warehouse_utilization_service.py
from apps.reporting.services.dashboard import warehouse_utilization_service

__all__ = []


def test_warehouse_utilization_returns_rows(scope, override_provider):
    override_provider("warehouse", "get_capacity_utilization", lambda scope, **kw: [
        {"scope": "warehouse", "warehouse_id": "1", "location_id": None, "unit": "unit", "capacity": 1000.0, "used": 500.0, "utilization_pct": 50.0},
    ])
    data = warehouse_utilization_service.build(scope)
    assert len(data["rows"]) == 1
    assert data["rows"][0]["utilization_pct"] == 50.0


def test_warehouse_utilization_empty(scope, override_provider):
    override_provider("warehouse", "get_capacity_utilization", lambda scope, **kw: [])
    data = warehouse_utilization_service.build(scope)
    assert data["rows"] == []