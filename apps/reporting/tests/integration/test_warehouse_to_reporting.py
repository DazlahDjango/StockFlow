# apps/reporting/tests/integration/test_warehouse_to_reporting.py
from apps.reporting.services.data import warehouse as warehouse_data

__all__ = []


def test_warehouse_flows_into_warehouse_provider(e2e_scope, e2e_warehouse):
    result = list(warehouse_data.get_warehouses(e2e_scope))
    ids = {w.pk for w in result}
    assert e2e_warehouse.pk in ids


def test_warehouse_summary_includes_active_warehouse(e2e_scope, e2e_warehouse):
    result = warehouse_data.get_warehouses_summary(e2e_scope)
    assert result["total"] >= 1
    assert result["active"] >= 1