from decimal import Decimal

import pytest

from apps.procurement.exceptions import ProcurementReceiptError
from apps.procurement.models import PurchaseOrderLine
from apps.procurement.services.goods_receipt import create_goods_receipt, post_goods_receipt, reverse_goods_receipt
from apps.procurement.services.purchase_order import approve_purchase_order, submit_purchase_order
from apps.procurement.services.reconciliation import compute_outstanding, recompute_order_receipt_status


pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.concurrency]


def _receipt_payload(purchase_order, quantity):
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


def test_recompute_after_partial_and_full_receipt(actor, tenant, purchase_order):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    approve_purchase_order(actor=actor, purchase_order=purchase_order)

    r1 = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, "3.0000"))
    post_goods_receipt(actor=actor, receipt=r1)
    recompute_order_receipt_status(actor=actor, order=purchase_order)
    outstanding = compute_outstanding(purchase_order)
    assert outstanding["outstanding"] == Decimal("7.0000")

    r2 = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, "7.0000"))
    post_goods_receipt(actor=actor, receipt=r2)
    recompute_order_receipt_status(actor=actor, order=purchase_order)
    outstanding = compute_outstanding(purchase_order)
    assert outstanding["outstanding"] == Decimal("0")


def test_reverse_returns_to_partial(actor, tenant, purchase_order):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    approve_purchase_order(actor=actor, purchase_order=purchase_order)

    r1 = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, "10.0000"))
    post_goods_receipt(actor=actor, receipt=r1)
    reverse_goods_receipt(actor=actor, receipt=r1, reason="error")
    order_line = PurchaseOrderLine.objects.for_order(purchase_order.pk).first()
    assert order_line.received_quantity == Decimal("0")


def test_reverse_below_zero_blocked(actor, tenant, purchase_order):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    approve_purchase_order(actor=actor, purchase_order=purchase_order)

    r1 = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, "4.0000"))
    post_goods_receipt(actor=actor, receipt=r1)

    order_line = PurchaseOrderLine.objects.for_order(purchase_order.pk).first()
    order_line.received_quantity = Decimal("3.0000")
    order_line.save(update_fields=["received_quantity"])

    with pytest.raises(ProcurementReceiptError):
        reverse_goods_receipt(actor=actor, receipt=r1, reason="bad")
    order_line.refresh_from_db()
    r1.refresh_from_db()
    assert order_line.received_quantity == Decimal("3.0000")
    assert r1.status == "posted"