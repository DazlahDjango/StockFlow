import threading
from decimal import Decimal

import pytest
from django.db import connection, connections, transaction

from apps.procurement.constants import GoodsReceiptStatus, PurchaseOrderStatus
from apps.procurement.models import GoodsReceipt, GoodsReceiptLine, PurchaseOrderLine
from apps.procurement.services.goods_receipt import create_goods_receipt, post_goods_receipt
from apps.procurement.services.purchase_order import approve_purchase_order, submit_purchase_order


pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.concurrency]


def _setup_approved_order(actor, purchase_order):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    return approve_purchase_order(actor=actor, purchase_order=purchase_order)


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


def test_concurrent_posting_respects_select_for_update(actor, tenant, purchase_order):
    _setup_approved_order(actor, purchase_order)

    r1 = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, "6.0000"))
    r2 = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, "6.0000"))

    results = []
    errors = []

    def worker(receipt):
        try:
            post_goods_receipt(actor=actor, receipt=receipt)
            results.append("ok")
        except Exception as exc:
            errors.append(type(exc).__name__)
        finally:
            connections.close_all()

    t1 = threading.Thread(target=worker, args=(r1,))
    t2 = threading.Thread(target=worker, args=(r2,))
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    order_line = PurchaseOrderLine.objects.for_order(purchase_order.pk).first()
    assert order_line.received_quantity == Decimal("6.0000")
    assert len(errors) == 1
    assert len(results) == 1


def test_sequential_postings_accumulate_correctly(actor, tenant, purchase_order):
    _setup_approved_order(actor, purchase_order)
    r1 = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, "4.0000"))
    r2 = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order, "6.0000"))
    post_goods_receipt(actor=actor, receipt=r1)
    post_goods_receipt(actor=actor, receipt=r2)
    order_line = PurchaseOrderLine.objects.for_order(purchase_order.pk).first()
    assert order_line.received_quantity == Decimal("10.0000")
    purchase_order.refresh_from_db()
    assert purchase_order.status == PurchaseOrderStatus.FULLY_RECEIVED