# apps/reporting/tests/integration/test_inventory_to_reporting.py
from decimal import Decimal

from apps.reporting.services.dashboard import kpi_service, stock_summary_service

__all__ = []


def test_stock_balance_flows_into_kpi(e2e_scope, e2e_stock_balance, e2e_product):
    data = kpi_service.build(e2e_scope, days=30)
    assert data["total_products"] >= 1
    assert Decimal(data["total_stock_units"]) >= 100


def test_stock_balance_flows_into_stock_summary(e2e_scope, e2e_stock_balance):
    data = stock_summary_service.build(e2e_scope, days=30)
    assert float(data["total_on_hand"]) >= 100
    assert float(data["total_reserved"]) >= 10
    assert float(data["total_available"]) >= 90


def test_balance_summary_by_warehouse(e2e_scope, e2e_stock_balance, e2e_warehouse):
    from apps.reporting.services.data import inventory as inventory_data
    result = inventory_data.get_balances_by_warehouse(e2e_scope)
    assert any(row["warehouse_id"] == e2e_warehouse.pk for row in result)