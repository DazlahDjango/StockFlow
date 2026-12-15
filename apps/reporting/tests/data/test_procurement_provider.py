# apps/reporting/tests/data/test_procurement_provider.py
from decimal import Decimal

import pytest

from apps.reporting.services.data import procurement

__all__ = []


def test_get_purchase_orders_summary(data_scope):
    result = procurement.get_purchase_orders_summary(data_scope, days=30)
    assert "total" in result
    assert "approved" in result
    assert "partially_received" in result
    assert "total_value" in result


def test_purchase_order_value_breakdowns_return_decimal_totals(data_scope, data_supplier, data_warehouse):
    from apps.procurement.models import PurchaseOrder, PurchaseOrderLine

    order = PurchaseOrder.objects.create(
        tenant=data_scope.tenant, supplier=data_supplier,
        destination_warehouse=data_warehouse, reference="PO-DATA-VALUE-001",
        status="draft", priority="normal", currency="USD",
    )
    PurchaseOrderLine.objects.create(
        tenant=data_scope.tenant,
        purchase_order=order,
        product_name="Test product",
        quantity=Decimal("1"),
        unit_price=Decimal("12.3456"),
        line_total=Decimal("12.3456"),
    )

    assert procurement.get_purchase_orders_summary(data_scope)["total_value"] == "12.3456"
    for rows in (
        procurement.get_purchase_orders_value_by_currency(data_scope),
        procurement.get_purchase_orders_value_by_supplier(data_scope),
        procurement.get_purchase_orders_value_by_status(data_scope),
    ):
        assert len(rows) == 1
        assert rows[0]["total_value"] == Decimal("12.3456")


def test_get_purchase_orders_summary_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    result = procurement.get_purchase_orders_summary(empty_scope, days=30)
    assert result["total"] == 0


def test_get_purchase_orders_returns_tenant_scoped(data_scope, data_supplier, data_warehouse):
    from apps.procurement.models import PurchaseOrder
    po = PurchaseOrder.objects.create(
        tenant=data_scope.tenant, supplier=data_supplier,
        destination_warehouse=data_warehouse, reference="PO-DATA-001",
        status="draft", priority="normal", currency="USD",
    )
    result = list(procurement.get_purchase_orders(data_scope))
    ids = {o.pk for o in result}
    assert po.pk in ids


def test_get_procurement_health_shape(data_scope):
    result = procurement.get_procurement_health(data_scope, days=30)
    assert "overdue_orders" in result
    assert "pending_approvals" in result


def test_get_procurement_pipeline_shape(data_scope):
    result = procurement.get_procurement_pipeline(data_scope)
    assert set(result.keys()) == {"requests", "orders", "receipts"}