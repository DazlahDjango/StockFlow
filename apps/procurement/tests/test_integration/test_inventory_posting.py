import pytest
from decimal import Decimal

from apps.procurement.constants import ReceiptLineStatus
from apps.procurement.exceptions import ProcurementIntegrationError
from apps.procurement.services.goods_receipt import create_goods_receipt, post_goods_receipt, reverse_goods_receipt
from apps.procurement.services.integration import inventory_posting
from apps.procurement.services.purchase_order import approve_purchase_order, submit_purchase_order


pytestmark = pytest.mark.django_db


class FakeInventoryService:
    def __init__(self):
        self.posted = []
        self.reversed = []

    def post_receipt_movement(self, **kwargs):
        self.posted.append(kwargs)
        return {"movement_id": f"m-{len(self.posted)}"}

    def reverse_receipt_movement(self, **kwargs):
        self.reversed.append(kwargs)
        return {"movement_id": f"rev-{len(self.reversed)}"}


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


def _patch_inventory(monkeypatch, fake):
    monkeypatch.setattr(inventory_posting, "_resolve_inventory_service", lambda: fake)


def test_post_receipt_calls_inventory(monkeypatch, actor, tenant, purchase_order):
    fake = FakeInventoryService()
    _patch_inventory(monkeypatch, fake)
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, quantity="4.0000"))
    post_goods_receipt(actor=actor, receipt=receipt)
    assert len(fake.posted) == 1
    call = fake.posted[0]
    assert call["source_type"] == "procurement.goods_receipt"
    assert call["source_id"] == str(receipt.pk)
    assert call["quantity"] == Decimal("4.0000")


def test_post_receipt_skips_non_posted_lines(monkeypatch, actor, tenant, purchase_order):
    fake = FakeInventoryService()
    _patch_inventory(monkeypatch, fake)
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    post_goods_receipt(actor=actor, receipt=receipt)
    assert len(fake.posted) == 1


def test_reverse_receipt_calls_inventory(monkeypatch, actor, tenant, purchase_order):
    fake = FakeInventoryService()
    _patch_inventory(monkeypatch, fake)
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    post_goods_receipt(actor=actor, receipt=receipt)
    reverse_goods_receipt(actor=actor, receipt=receipt, reason="mismatch")
    assert len(fake.reversed) == 1
    call = fake.reversed[0]
    assert call["source_type"] == "procurement.goods_receipt"
    assert call["quantity"] == Decimal("5.0000")


def test_post_receipt_fails_when_inventory_service_missing(monkeypatch, actor, tenant, purchase_order):
    def _raise():
        raise ProcurementIntegrationError("no service")
    monkeypatch.setattr(inventory_posting, "_resolve_inventory_service", _raise)
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    with pytest.raises(ProcurementIntegrationError):
        post_goods_receipt(actor=actor, receipt=receipt)


def test_post_receipt_requires_tenant(actor, tenant, purchase_order):
    class FakeEmpty(FakeInventoryService):
        pass
    fake = FakeEmpty()
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    with pytest.raises(ProcurementIntegrationError):
        inventory_posting.post_receipt_to_inventory(actor=actor, tenant=None, receipt=receipt, lines=list(receipt.lines.all()))


def test_post_receipt_requires_warehouse(actor, tenant, purchase_order):
    fake = FakeInventoryService()
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    receipt.warehouse = None
    with pytest.raises(ProcurementIntegrationError):
        inventory_posting.post_receipt_to_inventory(actor=actor, tenant=tenant, receipt=receipt, lines=list(receipt.lines.all()))