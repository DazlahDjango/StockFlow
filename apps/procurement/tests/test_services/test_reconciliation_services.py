import pytest
from decimal import Decimal

from apps.procurement.constants import PurchaseOrderStatus
from apps.procurement.exceptions import ProcurementReconciliationError
from apps.procurement.services.purchase_order import approve_purchase_order, submit_purchase_order
from apps.procurement.services.reconciliation import (
    compute_outstanding,
    compute_receipt_balance,
    line_outstanding,
    recompute_order_receipt_status,
)


pytestmark = pytest.mark.django_db


def test_line_outstanding_full(purchase_order):
    line = purchase_order.lines.first()
    assert line_outstanding(line) == Decimal("10.0000")


def test_line_outstanding_partial(purchase_order):
    line = purchase_order.lines.first()
    line.received_quantity = Decimal("3.0000")
    line.save()
    assert line_outstanding(line) == Decimal("7.0000")


def test_line_outstanding_complete(purchase_order):
    line = purchase_order.lines.first()
    line.received_quantity = Decimal("10.0000")
    line.save()
    assert line_outstanding(line) == Decimal("0")


def test_line_outstanding_none_raises():
    with pytest.raises(ProcurementReconciliationError):
        line_outstanding(None)


def test_compute_outstanding_success(purchase_order):
    result = compute_outstanding(purchase_order)
    assert result["total_quantity"] == Decimal("10.0000")
    assert result["total_received"] == Decimal("0")
    assert result["outstanding"] == Decimal("10.0000")


def test_compute_outstanding_none_raises():
    with pytest.raises(ProcurementReconciliationError):
        compute_outstanding(None)


def test_compute_receipt_balance_empty(goods_receipt):
    result = compute_receipt_balance(goods_receipt)
    assert result["posted_quantity"] == Decimal("0")
    assert result["draft_quantity"] == Decimal("5.0000")


def test_recompute_order_status_partial(actor, purchase_order):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    approve_purchase_order(actor=actor, purchase_order=purchase_order)
    line = purchase_order.lines.first()
    line.received_quantity = Decimal("3.0000")
    line.save()
    result = recompute_order_receipt_status(actor=actor, order=purchase_order)
    assert result.status == PurchaseOrderStatus.PARTIALLY_RECEIVED


def test_recompute_order_status_fully_received(actor, purchase_order):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    approve_purchase_order(actor=actor, purchase_order=purchase_order)
    line = purchase_order.lines.first()
    line.received_quantity = line.quantity
    line.save()
    result = recompute_order_receipt_status(actor=actor, order=purchase_order)
    assert result.status == PurchaseOrderStatus.FULLY_RECEIVED


def test_recompute_order_status_no_change_when_zero(actor, purchase_order):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    approve_purchase_order(actor=actor, purchase_order=purchase_order)
    result = recompute_order_receipt_status(actor=actor, order=purchase_order)
    assert result.status == PurchaseOrderStatus.APPROVED


def test_recompute_order_status_skips_cancelled(actor, purchase_order):
    purchase_order.mark_cancelled(by=None)
    purchase_order.save()
    result = recompute_order_receipt_status(actor=actor, order=purchase_order)
    assert result.status == PurchaseOrderStatus.CANCELLED


def test_recompute_order_status_none_raises(actor):
    with pytest.raises(ProcurementReconciliationError):
        recompute_order_receipt_status(actor=actor, order=None)