# apps/sales/tests/services/test_return_receipt.py

import pytest

from apps.sales.constants import ReturnDisposition, ReturnReason, ReturnStatus
from apps.sales.exceptions import ReturnNotMutable
from apps.sales.services import ReturnApprovalService
from apps.sales.services import ReturnReceiptService
from apps.sales.services import ReturnRequestService
from apps.sales.tests.factories.sales_order import SalesOrderFactory
from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory


def _approved(sales_actor, sales_tenant, sales_warehouse):
    order = SalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse, status="dispatched")
    line = SalesOrderLineFactory(order=order, warehouse=sales_warehouse, status="dispatched", quantity_ordered=5, quantity_fulfilled=5, quantity_dispatched=5)
    record = ReturnRequestService.request_return(actor=sales_actor, order_id=order.pk, lines=[{"order_line_id": line.pk, "quantity": "2"}], reason=ReturnReason.DAMAGED)
    ReturnApprovalService.approve(actor=sales_actor, return_order=record)
    record.refresh_from_db()
    return record


@pytest.mark.django_db
def test_receive_approved(sales_actor, sales_tenant, sales_warehouse):
    record = _approved(sales_actor, sales_tenant, sales_warehouse)
    received = ReturnReceiptService.receive(actor=sales_actor, return_order=record)
    assert received.status == ReturnStatus.RECEIVED
    assert received.received_at is not None


@pytest.mark.django_db
def test_receive_requires_approved(sales_actor, sales_tenant, sales_warehouse):
    order = SalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse, status="dispatched")
    line = SalesOrderLineFactory(order=order, warehouse=sales_warehouse, status="dispatched", quantity_ordered=5, quantity_fulfilled=5, quantity_dispatched=5)
    record = ReturnRequestService.request_return(actor=sales_actor, order_id=order.pk, lines=[{"order_line_id": line.pk, "quantity": "1"}], reason=ReturnReason.DAMAGED)
    with pytest.raises(ReturnNotMutable):
        ReturnReceiptService.receive(actor=sales_actor, return_order=record)


@pytest.mark.django_db
def test_record_line_received(sales_actor, sales_tenant, sales_warehouse):
    record = _approved(sales_actor, sales_tenant, sales_warehouse)
    line = record.lines.active().first()
    updated = ReturnReceiptService.record_line_received(actor=sales_actor, return_order=record, line=line, received_quantity="2")
    assert updated.quantity_processed == 2


@pytest.mark.django_db
def test_complete_inspection_requires_dispositions(sales_actor, sales_tenant, sales_warehouse):
    record = _approved(sales_actor, sales_tenant, sales_warehouse)
    ReturnReceiptService.receive(actor=sales_actor, return_order=record)
    from apps.sales.exceptions import SalesValidationError
    with pytest.raises(SalesValidationError):
        ReturnReceiptService.complete_inspection(actor=sales_actor, return_order=record)


@pytest.mark.django_db
def test_complete_inspection(sales_actor, sales_tenant, sales_warehouse):
    record = _approved(sales_actor, sales_tenant, sales_warehouse)
    ReturnReceiptService.receive(actor=sales_actor, return_order=record)
    line = record.lines.active().first()
    ReturnApprovalService.set_line_disposition(actor=sales_actor, return_order=record, line=line, disposition=ReturnDisposition.RESTOCK)
    completed = ReturnReceiptService.complete_inspection(actor=sales_actor, return_order=record)
    assert completed.status == ReturnStatus.INSPECTING