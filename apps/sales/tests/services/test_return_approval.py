# apps/sales/tests/services/test_return_approval.py

from decimal import Decimal

import pytest

from apps.sales.constants import ReturnDisposition, ReturnReason, ReturnStatus
from apps.sales.exceptions import ReturnNotApprovable, SalesValidationError
from apps.sales.services import ReturnApprovalService
from apps.sales.services import ReturnRequestService
from apps.sales.tests.factories.sales_order import SalesOrderFactory
from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory


def _requested(sales_actor, sales_tenant, sales_warehouse):
    order = SalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse, status="dispatched")
    line = SalesOrderLineFactory(order=order, warehouse=sales_warehouse, status="dispatched", quantity_ordered=5, quantity_fulfilled=5, quantity_dispatched=5)
    return ReturnRequestService.request_return(actor=sales_actor, order_id=order.pk, lines=[{"order_line_id": line.pk, "quantity": "2"}], reason=ReturnReason.DAMAGED)


@pytest.mark.django_db
def test_submit(sales_actor, sales_tenant, sales_warehouse):
    record = _requested(sales_actor, sales_tenant, sales_warehouse)
    submitted = ReturnApprovalService.submit_for_approval(actor=sales_actor, return_order=record)
    assert submitted.status == ReturnStatus.PENDING_APPROVAL


@pytest.mark.django_db
def test_approve(sales_actor, sales_tenant, sales_warehouse):
    record = _requested(sales_actor, sales_tenant, sales_warehouse)
    approved = ReturnApprovalService.approve(actor=sales_actor, return_order=record)
    assert approved.status == ReturnStatus.APPROVED
    assert approved.approved_by_id == sales_actor.user_id


@pytest.mark.django_db
def test_reject_requires_reason(sales_actor, sales_tenant, sales_warehouse):
    record = _requested(sales_actor, sales_tenant, sales_warehouse)
    with pytest.raises(SalesValidationError):
        ReturnApprovalService.reject(actor=sales_actor, return_order=record, reason="")


@pytest.mark.django_db
def test_reject(sales_actor, sales_tenant, sales_warehouse):
    record = _requested(sales_actor, sales_tenant, sales_warehouse)
    rejected = ReturnApprovalService.reject(actor=sales_actor, return_order=record, reason="invalid")
    assert rejected.status == ReturnStatus.REJECTED


@pytest.mark.django_db
def test_set_line_disposition(sales_actor, sales_tenant, sales_warehouse):
    record = _requested(sales_actor, sales_tenant, sales_warehouse)
    ReturnApprovalService.approve(actor=sales_actor, return_order=record)
    line = record.lines.active().first()
    updated = ReturnApprovalService.set_line_disposition(actor=sales_actor, return_order=record, line=line, disposition=ReturnDisposition.RESTOCK)
    assert updated.disposition == ReturnDisposition.RESTOCK


@pytest.mark.django_db
def test_set_invalid_disposition(sales_actor, sales_tenant, sales_warehouse):
    record = _requested(sales_actor, sales_tenant, sales_warehouse)
    ReturnApprovalService.approve(actor=sales_actor, return_order=record)
    line = record.lines.active().first()
    with pytest.raises(SalesValidationError):
        ReturnApprovalService.set_line_disposition(actor=sales_actor, return_order=record, line=line, disposition="not-a-real-thing")


@pytest.mark.django_db
def test_refund_breakdown(sales_actor, sales_tenant, sales_warehouse):
    record = _requested(sales_actor, sales_tenant, sales_warehouse)
    breakdown = ReturnApprovalService.compute_refund_breakdown(record)
    assert "refundable_total" in breakdown
    assert "restock_fee_total" in breakdown