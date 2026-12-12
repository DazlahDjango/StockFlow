import pytest
from decimal import Decimal

from apps.procurement.constants import ApprovalTargetType, GoodsReceiptStatus, PurchaseOrderStatus, PurchaseRequestStatus
from apps.procurement.services.approval import act_on_approval, request_approval
from apps.procurement.constants import ApprovalDecision
from apps.procurement.services.goods_receipt import create_goods_receipt, post_goods_receipt
from apps.procurement.services.integration import inventory_posting
from apps.procurement.services.purchase_order import approve_purchase_order, create_purchase_order, submit_purchase_order
from apps.procurement.services.purchase_request import create_purchase_request, submit_purchase_request


pytestmark = [pytest.mark.django_db, pytest.mark.integration]


class FakeInventory:
    def __init__(self):
        self.posted = []

    def post(self, request):
        self.posted.append(request)
        return {"movement_id": f"m-{len(self.posted)}", "request": request}


class FakeMovementRequest:
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)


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


def test_two_tenants_full_workflow_isolated(monkeypatch, actor, other_actor, tenant, other_tenant, warehouse, other_warehouse, supplier, other_supplier, product, other_product):
    fake = FakeInventory()
    monkeypatch.setattr(inventory_posting, "_resolve_ledger_service", lambda: (fake, FakeMovementRequest))

    pr_a = create_purchase_request(
        actor=actor,
        tenant=tenant,
        data={"title": "A Request", "warehouse": warehouse, "preferred_supplier": supplier, "lines": [_line(product, quantity="10.0000")]},
    )
    pr_b = create_purchase_request(
        actor=other_actor,
        tenant=other_tenant,
        data={"title": "B Request", "warehouse": other_warehouse, "preferred_supplier": other_supplier, "lines": [_line(other_product, quantity="10.0000")]},
    )
    assert pr_a.tenant_id != pr_b.tenant_id

    submit_purchase_request(actor=actor, purchase_request=pr_a)
    submit_purchase_request(actor=other_actor, purchase_request=pr_b)

    order_a = create_purchase_order(
        actor=actor,
        tenant=tenant,
        data={"supplier": supplier, "destination_warehouse": warehouse, "source_request": pr_a, "lines": [_line(product, quantity="10.0000")]},
    )
    order_b = create_purchase_order(
        actor=other_actor,
        tenant=other_tenant,
        data={"supplier": other_supplier, "destination_warehouse": other_warehouse, "source_request": pr_b, "lines": [_line(other_product, quantity="10.0000")]},
    )

    submit_purchase_order(actor=actor, purchase_order=order_a)
    submit_purchase_order(actor=other_actor, purchase_order=order_b)
    approve_purchase_order(actor=actor, purchase_order=order_a)
    approve_purchase_order(actor=other_actor, purchase_order=order_b)

    receipt_a = create_goods_receipt(
        actor=actor,
        tenant=tenant,
        data={
            "purchase_order": order_a,
            "warehouse": warehouse,
            "supplier": supplier,
            "lines": [
                {
                    "purchase_order_line": order_a.lines.first(),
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
    receipt_b = create_goods_receipt(
        actor=other_actor,
        tenant=other_tenant,
        data={
            "purchase_order": order_b,
            "warehouse": other_warehouse,
            "supplier": other_supplier,
            "lines": [
                {
                    "purchase_order_line": order_b.lines.first(),
                    "product": other_product,
                    "product_sku": other_product.sku,
                    "product_name": other_product.name,
                    "unit_of_measure": "PCS",
                    "quantity": Decimal("10.0000"),
                    "position": 1,
                }
            ],
        },
    )

    post_goods_receipt(actor=actor, receipt=receipt_a)
    post_goods_receipt(actor=other_actor, receipt=receipt_b)

    order_a.refresh_from_db()
    order_b.refresh_from_db()
    assert order_a.status == PurchaseOrderStatus.FULLY_RECEIVED
    assert order_b.status == PurchaseOrderStatus.FULLY_RECEIVED
    assert len(fake.posted) == 2
    assert {call.tenant.pk for call in fake.posted} == {tenant.pk, other_tenant.pk}
    assert {call.metadata["procurement_receipt_id"] for call in fake.posted} == {
        str(receipt_a.pk),
        str(receipt_b.pk),
    }


def test_actor_cannot_approve_other_tenant_approval(actor, other_actor, tenant, other_tenant, warehouse, supplier, product):
    from apps.procurement.services.purchase_order import create_purchase_order, submit_purchase_order
    order = create_purchase_order(
        actor=actor,
        tenant=tenant,
        data={"supplier": supplier, "destination_warehouse": warehouse, "lines": [_line(product)]},
    )
    submit_purchase_order(actor=actor, purchase_order=order)
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=order.pk)
    with pytest.raises(Exception):
        act_on_approval(actor=other_actor, approval=approval, decision=ApprovalDecision.APPROVE)