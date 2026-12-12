import pytest
from decimal import Decimal

from apps.procurement.exceptions import ProcurementIntegrationError
from apps.procurement.services.goods_receipt import create_goods_receipt, post_goods_receipt, reverse_goods_receipt
from apps.procurement.services.integration import inventory_posting
from apps.procurement.services.purchase_order import approve_purchase_order, submit_purchase_order


pytestmark = pytest.mark.django_db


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


def _approved_order(purchase_order, actor):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    return approve_purchase_order(actor=actor, purchase_order=purchase_order)


def _receipt_payload(purchase_order, quantity="5.0000"):
    line = purchase_order.lines.first()
    return {
        "purchase_order": purchase_order,
        "warehouse": purchase_order.destination_warehouse,
        "supplier": purchase_order.supplier,
        "lines": [
            {
                "purchase_order_line": line,
                "product": line.product,
                "product_sku": line.product_sku,
                "product_name": line.product_name,
                "unit_of_measure": line.unit_of_measure,
                "quantity": Decimal(quantity),
                "position": 1,
            }
        ],
    }


def _patch(monkeypatch, fake):
    monkeypatch.setattr(inventory_posting, "_resolve_ledger_service", lambda: (fake, FakeMovementRequest))


def test_post_receipt_calls_inventory(monkeypatch, actor, tenant, purchase_order):
    fake = FakeLedgerService()
    _patch(monkeypatch, fake)
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, quantity="4.0000"))
    post_goods_receipt(actor=actor, receipt=receipt)
    assert len(fake.posted) == 1
    request = fake.posted[0]
    assert request.quantity == Decimal("4.0000")
    assert request.idempotency_key.startswith("procurement.receipt.post:")


def test_reverse_receipt_calls_inventory(monkeypatch, actor, tenant, purchase_order):
    fake = FakeLedgerService()
    _patch(monkeypatch, fake)
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    post_goods_receipt(actor=actor, receipt=receipt)
    reverse_goods_receipt(actor=actor, receipt=receipt, reason="mismatch")
    assert len(fake.posted) == 2
    reverse_request = fake.posted[1]
    assert reverse_request.idempotency_key.startswith("procurement.receipt.reverse:")


def test_post_receipt_fails_when_inventory_service_missing(monkeypatch, actor, tenant, purchase_order):
    monkeypatch.setattr(inventory_posting, "_resolve_ledger_service", lambda: (None, None))
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    with pytest.raises(ProcurementIntegrationError):
        inventory_posting.post_receipt_to_inventory(actor=actor, tenant=tenant, receipt=receipt, lines=list(receipt.lines.all()))


def test_post_receipt_requires_tenant(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    with pytest.raises(ProcurementIntegrationError):
        inventory_posting.post_receipt_to_inventory(actor=actor, tenant=None, receipt=receipt, lines=list(receipt.lines.all()))


def test_post_receipt_requires_warehouse(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    receipt.warehouse_id = None
    with pytest.raises(ProcurementIntegrationError):
        inventory_posting.post_receipt_to_inventory(actor=actor, tenant=tenant, receipt=receipt, lines=list(receipt.lines.all()))