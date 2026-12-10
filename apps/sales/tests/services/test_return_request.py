# apps/sales/tests/services/test_return_request.py

from decimal import Decimal

import pytest

from apps.sales.constants import ReturnReason, ReturnStatus, SalesOrderLineStatus
from apps.sales.exceptions import InsufficientReturnableQuantity, SalesValidationError
from apps.sales.services import ReturnRequestService
from apps.sales.tests.factories.sales_order import SalesOrderFactory
from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory


def _dispatched_order(sales_tenant, sales_warehouse):
    order = SalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse, status="dispatched")
    line = SalesOrderLineFactory(
        order=order,
        warehouse=sales_warehouse,
        status=SalesOrderLineStatus.DISPATCHED,
        quantity_ordered=5,
        quantity_reserved=5,
        quantity_fulfilled=5,
        quantity_dispatched=5,
    )
    return order, line


@pytest.mark.django_db
def test_request_return(sales_actor, sales_tenant, sales_warehouse):
    order, line = _dispatched_order(sales_tenant, sales_warehouse)
    record = ReturnRequestService.request_return(
        actor=sales_actor,
        order_id=order.pk,
        lines=[{"order_line_id": line.pk, "quantity": "2"}],
        reason=ReturnReason.DAMAGED,
    )
    assert record.status == ReturnStatus.REQUESTED
    assert record.quantity_returned == Decimal("2")


@pytest.mark.django_db
def test_reject_non_dispatched_order(sales_actor, sales_tenant, sales_warehouse):
    from apps.sales.tests.factories.sales_order import ConfirmedSalesOrderFactory
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    SalesOrderLineFactory(order=order, warehouse=sales_warehouse)
    with pytest.raises(Exception):
        ReturnRequestService.request_return(
            actor=sales_actor,
            order_id=order.pk,
            lines=[{"order_line_id": 1, "quantity": "1"}],
            reason=ReturnReason.DAMAGED,
        )


@pytest.mark.django_db
def test_reject_empty_lines(sales_actor, sales_tenant, sales_warehouse):
    order, line = _dispatched_order(sales_tenant, sales_warehouse)
    with pytest.raises(SalesValidationError):
        ReturnRequestService.request_return(actor=sales_actor, order_id=order.pk, lines=[], reason=ReturnReason.DAMAGED)


@pytest.mark.django_db
def test_reject_other_without_details(sales_actor, sales_tenant, sales_warehouse):
    order, line = _dispatched_order(sales_tenant, sales_warehouse)
    with pytest.raises(SalesValidationError):
        ReturnRequestService.request_return(
            actor=sales_actor,
            order_id=order.pk,
            lines=[{"order_line_id": line.pk, "quantity": "1"}],
            reason=ReturnReason.OTHER,
            reason_details="",
        )


@pytest.mark.django_db
def test_reject_excess_quantity(sales_actor, sales_tenant, sales_warehouse):
    order, line = _dispatched_order(sales_tenant, sales_warehouse)
    with pytest.raises(InsufficientReturnableQuantity):
        ReturnRequestService.request_return(
            actor=sales_actor,
            order_id=order.pk,
            lines=[{"order_line_id": line.pk, "quantity": "100"}],
            reason=ReturnReason.DAMAGED,
        )


@pytest.mark.django_db
def test_cancel_return(sales_actor, sales_tenant, sales_warehouse):
    order, line = _dispatched_order(sales_tenant, sales_warehouse)
    record = ReturnRequestService.request_return(actor=sales_actor, order_id=order.pk, lines=[{"order_line_id": line.pk, "quantity": "1"}], reason=ReturnReason.DAMAGED)
    cancelled = ReturnRequestService.cancel_return(actor=sales_actor, return_order=record, reason="changed mind")
    assert cancelled.status == ReturnStatus.CANCELLED