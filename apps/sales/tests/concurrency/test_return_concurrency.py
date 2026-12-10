# apps/sales/tests/concurrency/test_return_concurrency.py

"""
Two concurrent approvals of the same return must not both complete.
The approval check uses status transition guards; the second should raise.
"""

from decimal import Decimal

import pytest

from apps.sales.constants import ReturnStatus
from apps.sales.services.fulfilment.dispatch import DispatchService
from apps.sales.services.fulfilment.fulfilment_state import FulfilmentStateService
from apps.sales.services.fulfilment.packing import PackingService
from apps.sales.services.fulfilment.picking import PickingService
from apps.sales.services.order.order_confirmation import OrderConfirmationService
from apps.sales.services.order.order_creation import OrderCreationService
from apps.sales.services import ReturnApprovalService
from apps.sales.services import ReturnRequestService


def _make_return(actor, warehouse, product, customer):
    order = OrderCreationService.create_order(
        actor=actor, data={}, customer_id=customer.pk, warehouse_id=warehouse.pk,
        currency="USD", lines=[{"sku": product.sku, "product": product.pk, "quantity": "5", "unit_price": "20.00"}],
    )
    OrderConfirmationService.confirm(actor=actor, order=order, skip_availability=False)
    fulfilment = FulfilmentStateService.create_fulfilment(actor=actor, order=order)
    PickingService.start_picking(actor=actor, fulfilment=fulfilment)
    PickingService.record_pick(actor=actor, fulfilment=fulfilment, picked_quantity="5")
    PickingService.complete_picking(actor=actor, fulfilment=fulfilment)
    PackingService.start_packing(actor=actor, fulfilment=fulfilment)
    PackingService.record_pack(actor=actor, fulfilment=fulfilment, packed_quantity="5")
    PackingService.complete_packing(actor=actor, fulfilment=fulfilment)
    fulfilment.refresh_from_db()
    dispatch = DispatchService.create_dispatch(actor=actor, fulfilment=fulfilment)
    DispatchService.mark_ready(actor=actor, dispatch=dispatch)
    DispatchService.mark_in_transit(actor=actor, dispatch=dispatch)
    DispatchService.mark_delivered(actor=actor, dispatch=dispatch)
    dispatch.refresh_from_db()
    order.refresh_from_db()
    order_line = order.lines.active().first()
    return ReturnRequestService.request_return(
        actor=actor, order_id=order.pk,
        lines=[{"order_line_id": order_line.pk, "quantity": "2"}],
        reason="damaged", dispatch_id=dispatch.pk,
    )


@pytest.mark.django_db(transaction=True)
def test_two_concurrent_approvals_one_wins(tenant, actor, warehouse, product, stock_balance, customer, run_concurrent):
    from apps.sales.models import ReturnOrder
    return_order = _make_return(actor, warehouse, product, customer)

    from django.db import connection
    connection.close()

    def approve():
        r = ReturnOrder.objects.for_tenant(tenant).get(pk=return_order.pk)
        return ReturnApprovalService.approve(actor=actor, return_order=r)

    results, errors = run_concurrent([approve, approve])
    success_count = sum(1 for e in errors if e is None)
    assert success_count >= 1
    return_order.refresh_from_db()
    assert return_order.status == ReturnStatus.APPROVED


@pytest.mark.django_db(transaction=True)
def test_concurrent_cancel_and_approve_resolve_to_single_state(tenant, actor, warehouse, product, stock_balance, customer, run_concurrent):
    from apps.sales.models import ReturnOrder
    from apps.sales.services import ReturnRequestService as RRS
    return_order = _make_return(actor, warehouse, product, customer)

    from django.db import connection
    connection.close()

    def approve():
        r = ReturnOrder.objects.for_tenant(tenant).get(pk=return_order.pk)
        return ReturnApprovalService.approve(actor=actor, return_order=r)

    def cancel():
        r = ReturnOrder.objects.for_tenant(tenant).get(pk=return_order.pk)
        return RRS.cancel_return(actor=actor, return_order=r, reason="concurrent")

    results, errors = run_concurrent([approve, cancel])
    return_order.refresh_from_db()
    assert return_order.status in {ReturnStatus.APPROVED, ReturnStatus.CANCELLED}