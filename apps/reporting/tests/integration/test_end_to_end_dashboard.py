# apps/reporting/tests/integration/test_end_to_end_dashboard.py
from decimal import Decimal

from apps.reporting.services.dashboard import dashboard_composite_service

__all__ = []


def test_dashboard_composite_on_real_data(e2e_scope, e2e_stock_balance, e2e_product, e2e_warehouse):
    """The composite dashboard builds end-to-end from real inventory data."""
    data = dashboard_composite_service.build(e2e_scope, days=30)
    assert data["kpi"]["total_products"] >= 1
    assert Decimal(data["kpi"]["total_stock_units"]) >= 100
    assert data["stock_summary"]["total_on_hand"]
    assert isinstance(data["stock_by_location"]["rows"], list)
    assert isinstance(data["stock_by_category"]["rows"], list)
    assert isinstance(data["recent_activity"]["rows"], list)
    assert isinstance(data["warehouse_utilization"]["rows"], list)


def test_dashboard_reflects_new_stock_balance(e2e_scope, e2e_tenant, e2e_warehouse, e2e_product, e2e_owner):
    """Add a balance after the first dashboard read → the next read reflects it."""
    from apps.inventory.models import StockBalance
    first = dashboard_composite_service.build(e2e_scope, days=30)
    StockBalance.objects.create(
        tenant=e2e_tenant, warehouse=e2e_warehouse, product=e2e_product,
        quantity_on_hand=200, quantity_reserved=0,
        created_by=e2e_owner, updated_by=e2e_owner,
    )
    second = dashboard_composite_service.build(e2e_scope, days=30)
    assert Decimal(second["kpi"]["total_stock_units"]) > Decimal(first["kpi"]["total_stock_units"])