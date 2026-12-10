import pytest
from decimal import Decimal

from apps.procurement.constants import GoodsReceiptStatus, PurchaseOrderStatus, ReceiptLineStatus
from apps.procurement.exceptions import (
    GoodsReceiptNotFoundError,
    ProcurementReceiptError,
    ProcurementValidationError,
    ProcurementPermissionDenied,
)
from apps.procurement.models import GoodsReceipt, GoodsReceiptLine, PurchaseOrderLine
from apps.procurement.services.goods_receipt import (
    cancel_goods_receipt,
    create_goods_receipt,
    get_goods_receipt,
    list_goods_receipts,
    post_goods_receipt,
    reverse_goods_receipt,
    update_goods_receipt,
)
from apps.procurement.services.purchase_order import approve_purchase_order, submit_purchase_order


pytestmark = pytest.mark.django_db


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


def test_create_goods_receipt_success(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    result = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    assert result.pk is not None
    assert result.status == GoodsReceiptStatus.DRAFT
    assert result.lines.count() == 1


def test_create_goods_receipt_requires_purchase_order(actor, tenant, warehouse, supplier):
    with pytest.raises(ProcurementValidationError):
        create_goods_receipt(actor=actor, tenant=tenant, data={"warehouse": warehouse, "supplier": supplier, "lines": []})


def test_create_goods_receipt_rejects_draft_order(actor, tenant, purchase_order):
    with pytest.raises(Exception):
        create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))


def test_create_goods_receipt_rejects_quantity_over_outstanding(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    with pytest.raises(ProcurementPermissionDenied):
        create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, quantity="50.0000"))


def test_update_goods_receipt_success(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    result = update_goods_receipt(actor=actor, receipt=receipt, data={"notes": "new note"})
    assert result.notes == "new note"


def test_update_goods_receipt_rejects_posted(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    post_goods_receipt(actor=actor, receipt=receipt)
    with pytest.raises(Exception):
        update_goods_receipt(actor=actor, receipt=receipt, data={"notes": "x"})


def test_post_goods_receipt_updates_order_line(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, quantity="4.0000"))
    post_goods_receipt(actor=actor, receipt=receipt)
    order_line = purchase_order.lines.first()
    order_line.refresh_from_db()
    assert order_line.received_quantity == Decimal("4.0000")
    receipt.refresh_from_db()
    assert receipt.status == GoodsReceiptStatus.POSTED
    assert receipt.posted_at is not None


def test_post_goods_receipt_marks_order_partially_received(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, quantity="4.0000"))
    post_goods_receipt(actor=actor, receipt=receipt)
    purchase_order.refresh_from_db()
    assert purchase_order.status == PurchaseOrderStatus.PARTIALLY_RECEIVED


def test_post_goods_receipt_marks_order_fully_received(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, quantity="10.0000"))
    post_goods_receipt(actor=actor, receipt=receipt)
    purchase_order.refresh_from_db()
    assert purchase_order.status == PurchaseOrderStatus.FULLY_RECEIVED


def test_post_goods_receipt_from_draft_required(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    post_goods_receipt(actor=actor, receipt=receipt)
    with pytest.raises(Exception):
        post_goods_receipt(actor=actor, receipt=receipt)


def test_cancel_goods_receipt_success(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    result = cancel_goods_receipt(actor=actor, receipt=receipt, reason="duplicate")
    assert result.status == GoodsReceiptStatus.CANCELLED


def test_cancel_goods_receipt_rejects_posted(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    post_goods_receipt(actor=actor, receipt=receipt)
    with pytest.raises(ProcurementReceiptError):
        cancel_goods_receipt(actor=actor, receipt=receipt, reason="x")


def test_reverse_goods_receipt_success(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, quantity="4.0000"))
    post_goods_receipt(actor=actor, receipt=receipt)
    result = reverse_goods_receipt(actor=actor, receipt=receipt, reason="wrong shipment")
    order_line = purchase_order.lines.first()
    order_line.refresh_from_db()
    assert order_line.received_quantity == Decimal("0.0000")
    assert result.status == GoodsReceiptStatus.REVERSED


def test_reverse_goods_receipt_rejects_draft(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    with pytest.raises(Exception):
        reverse_goods_receipt(actor=actor, receipt=receipt, reason="x")


def test_get_goods_receipt_success(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    result = get_goods_receipt(actor=actor, tenant=tenant, receipt_id=receipt.pk)
    assert result.pk == receipt.pk


def test_get_goods_receipt_missing(actor, tenant):
    import uuid
    with pytest.raises(GoodsReceiptNotFoundError):
        get_goods_receipt(actor=actor, tenant=tenant, receipt_id=uuid.uuid4())


def test_list_goods_receipts_scopes_to_tenant(actor, tenant, purchase_order):
    _approved_order(purchase_order, actor)
    create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    qs = list_goods_receipts(actor=actor, tenant=tenant)
    assert qs.count() == 1