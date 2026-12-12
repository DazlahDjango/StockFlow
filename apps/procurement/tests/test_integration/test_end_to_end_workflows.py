import pytest
from decimal import Decimal

from apps.procurement.constants import (
    GoodsReceiptStatus,
    PurchaseOrderStatus,
    PurchaseRequestStatus,
    ReceiptLineStatus,
)
from apps.procurement.services.goods_receipt import create_goods_receipt, post_goods_receipt
from apps.procurement.services.integration import inventory_posting
from apps.procurement.services.purchase_order import (
    approve_purchase_order,
    create_purchase_order,
    submit_purchase_order,
)
from apps.procurement.services.purchase_request import (
    create_purchase_request,
    submit_purchase_request,
)


pytestmark = [pytest.mark.django_db, pytest.mark.integration]


class FakeMovementRequest:
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)


class FakeLedgerService:
    def __init__(self):
        self.posted = []

    def post(self, request):
        self.posted.append(request)
        return {"movement_id": f"m-{len(self.posted)}", "request": request}


def _line(product, quantity="5.0000", price="100.0000"):
    return {
        "product": product,
        "product_sku": product.sku,
        "product_name": product.name,
        "unit_of_measure": "PCS",
        "quantity": Decimal(quantity),
        "estimated_unit_price": Decimal(price),
        "unit_price": Decimal(price),
        "position": 1,
    }


def test_purchase_request_to_stock_flow(monkeypatch, actor, tenant, warehouse, supplier, product):
    fake = FakeLedgerService()
    monkeypatch.setattr(inventory_posting, "_resolve_ledger_service", lambda: (fake, FakeMovementRequest))

    pr = create_purchase_request(
        actor=actor,
        tenant=tenant,
        data={"title": "Full Flow Request", "warehouse": warehouse, "preferred_supplier": supplier, "lines": [_line(product, quantity="10.0000")]},
    )
    assert pr.status == PurchaseRequestStatus.DRAFT

    pr = submit_purchase_request(actor=actor, purchase_request=pr)
    assert pr.status == PurchaseRequestStatus.SUBMITTED

    order = create_purchase_order(
        actor=actor,
        tenant=tenant,
        data={
            "supplier": supplier,
            "destination_warehouse": warehouse,
            "source_request": pr,
            "lines": [_line(product, quantity="10.0000")],
        },
    )
    assert order.status == PurchaseOrderStatus.DRAFT

    order = submit_purchase_order(actor=actor, purchase_order=order)
    assert order.status == PurchaseOrderStatus.PENDING_APPROVAL

    order = approve_purchase_order(actor=actor, purchase_order=order)
    assert order.status == PurchaseOrderStatus.APPROVED

    receipt = create_goods_receipt(
        actor=actor,
        tenant=tenant,
        data={
            "purchase_order": order,
            "warehouse": warehouse,
            "supplier": supplier,
            "lines": [
                {
                    "purchase_order_line": order.lines.first(),
                    "product": product,
                    "product_sku": product.sku,
                    "product_name": product.name,
                    "unit_of_measure": "PCS",
                    "quantity": Decimal("10.0000"),
                    "position": 1,
                }
            ],
        },
    )
    assert receipt.status == GoodsReceiptStatus.DRAFT

    receipt = post_goods_receipt(actor=actor, receipt=receipt)
    assert receipt.status == GoodsReceiptStatus.POSTED
    order.refresh_from_db()
    assert order.status == PurchaseOrderStatus.FULLY_RECEIVED
    assert len(fake.posted) == 1


def test_partial_receipt_flow(monkeypatch, actor, tenant, warehouse, supplier, product):
    fake = FakeLedgerService()
    monkeypatch.setattr(inventory_posting, "_resolve_ledger_service", lambda: (fake, FakeMovementRequest))

    order = create_purchase_order(
        actor=actor,
        tenant=tenant,
        data={"supplier": supplier, "destination_warehouse": warehouse, "lines": [_line(product, quantity="10.0000")]},
    )
    submit_purchase_order(actor=actor, purchase_order=order)
    approve_purchase_order(actor=actor, purchase_order=order)

    receipt = create_goods_receipt(
        actor=actor,
        tenant=tenant,
        data={
            "purchase_order": order,
            "warehouse": warehouse,
            "supplier": supplier,
            "lines": [
                {
                    "purchase_order_line": order.lines.first(),
                    "product": product,
                    "product_sku": product.sku,
                    "product_name": product.name,
                    "unit_of_measure": "PCS",
                    "quantity": Decimal("4.0000"),
                    "position": 1,
                }
            ],
        },
    )
    post_goods_receipt(actor=actor, receipt=receipt)
    order.refresh_from_db()
    assert order.status == PurchaseOrderStatus.PARTIALLY_RECEIVED
    order_line = order.lines.first()
    assert order_line.received_quantity == Decimal("4.0000")
    assert order_line.quantity - order_line.received_quantity == Decimal("6.0000")


def test_tenant_isolation_end_to_end(monkeypatch, actor, other_actor, tenant, other_tenant, warehouse, other_warehouse, supplier, other_supplier, product, other_product):
    fake = FakeLedgerService()
    monkeypatch.setattr(inventory_posting, "_resolve_ledger_service", lambda: (fake, FakeMovementRequest))

    pr_a = create_purchase_request(
        actor=actor,
        tenant=tenant,
        data={"title": "A Request", "warehouse": warehouse, "lines": [_line(product)]},
    )
    pr_b = create_purchase_request(
        actor=other_actor,
        tenant=other_tenant,
        data={"title": "B Request", "warehouse": other_warehouse, "lines": [_line(other_product)]},
    )
    assert pr_a.tenant_id != pr_b.tenant_id
    assert pr_a.pk != pr_b.pk
    assert pr_a.reference == pr_b.reference