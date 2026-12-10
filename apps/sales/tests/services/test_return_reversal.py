# apps/sales/tests/services/test_return_reversal.py

import pytest

from apps.sales.constants import ReturnDisposition, ReturnReason, ReturnStatus
from apps.sales.exceptions import ReturnNotMutable, SalesValidationError
from apps.sales.services import ReturnApprovalService
from apps.sales.services import ReturnReceiptService
from apps.sales.services import ReturnRequestService
from apps.sales.services import ReturnReversalService
from apps.sales.tests.factories.sales_order import SalesOrderFactory
from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory


def _received(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = SalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse, status="dispatched")
    line = SalesOrderLineFactory(order=order, warehouse=sales_warehouse, status="dispatched", quantity_ordered=5, quantity_fulfilled=5, quantity_dispatched=5)
    record = ReturnRequestService.request_return(actor=sales_actor, order_id=order.pk, lines=[{"order_line_id": line.pk, "quantity": "2"}], reason=ReturnReason.DAMAGED)
    ReturnApprovalService.approve(actor=sales_actor, return_order=record)
    record.refresh_from_db()
    ReturnReceiptService.receive(actor=sales_actor, return_order=record)
    return record


@pytest.mark.django_db
def test_restock(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    record = _received(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services)
    line = record.lines.active().first()
    ReturnApprovalService.set_line_disposition(actor=sales_actor, return_order=record, line=line, disposition=ReturnDisposition.RESTOCK)
    restocked = ReturnReversalService.restock(actor=sales_actor, return_order=record)
    assert restocked.quantity_restocked > 0
    assert stub_inventory_services.filter("ReceiptService.post")


@pytest.mark.django_db
def test_restock_rejects_no_lines(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    record = _received(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services)
    with pytest.raises(SalesValidationError):
        ReturnReversalService.restock(actor=sales_actor, return_order=record)


@pytest.mark.django_db
def test_write_off_scrap(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    record = _received(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services)
    line = record.lines.active().first()
    ReturnApprovalService.set_line_disposition(actor=sales_actor, return_order=record, line=line, disposition=ReturnDisposition.SCRAP)
    written_off = ReturnReversalService.write_off(actor=sales_actor, return_order=record, reason="damaged beyond repair")
    assert written_off.quantity_written_off > 0


@pytest.mark.django_db
def test_write_off_rejects_no_eligible_lines(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    record = _received(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services)
    with pytest.raises(SalesValidationError):
        ReturnReversalService.write_off(actor=sales_actor, return_order=record, reason="test")


@pytest.mark.django_db
def test_reverse_requires_reason(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    record = _received(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services)
    with pytest.raises(SalesValidationError):
        ReturnReversalService.reverse_return(actor=sales_actor, return_order=record, reason="")


@pytest.mark.django_db
def test_reverse_terminal_rejected(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    record = _received(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services)
    from apps.sales.models import ReturnOrder
    ReturnOrder.objects.filter(pk=record.pk).update(status=ReturnStatus.COMPLETED)
    record.refresh_from_db()
    with pytest.raises(ReturnNotMutable):
        ReturnReversalService.reverse_return(actor=sales_actor, return_order=record, reason="void")