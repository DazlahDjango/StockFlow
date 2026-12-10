# apps/sales/tests/integration/test_return_to_stock_flow.py

"""
Return → stock end-to-end:

1. Order dispatched and delivered.
2. Return requested, approved, received.
3. Disposition set to RESTOCK.
4. Restock posts an inventory RECEIPT, increasing on_hand.
5. Disposition set to SCRAP → write-off does NOT increase on_hand.
"""

from decimal import Decimal

import pytest

from apps.sales.constants import ReturnDisposition, ReturnReason, ReturnStatus
from apps.sales.services.fulfilment.dispatch import DispatchService
from apps.sales.services.fulfilment.fulfilment_state import FulfilmentStateService
from apps.sales.services.fulfilment.packing import PackingService
from apps.sales.services.fulfilment.picking import PickingService
from apps.sales.services.order.order_confirmation import OrderConfirmationService
from apps.sales.services.order.order_creation import OrderCreationService
from apps.sales.services import ReturnApprovalService
from apps.sales.services import ReturnReceiptService
from apps.sales.services import ReturnRequestService
from apps.sales.services import ReturnReversalService


def _dispatch_and_deliver(actor, warehouse, product, customer, quantity="5"):
    from apps.inventory.models import StockBalance
    order = OrderCreationService.create_order(
        actor=actor,
        data={},
        customer_id=customer.pk,
        warehouse_id=warehouse.pk,
        currency="USD",
        lines=[{"sku": product.sku, "product": product.pk, "quantity": quantity, "unit_price": "20.00"}],
    )
    OrderConfirmationService.confirm(actor=actor, order=order, skip_availability=False)
    fulfilment = FulfilmentStateService.create_fulfilment(actor=actor, order=order)
    PickingService.start_picking(actor=actor, fulfilment=fulfilment)
    PickingService.record_pick(actor=actor, fulfilment=fulfilment, picked_quantity=quantity)
    PickingService.complete_picking(actor=actor, fulfilment=fulfilment)
    PackingService.start_packing(actor=actor, fulfilment=fulfilment)
    PackingService.record_pack(actor=actor, fulfilment=fulfilment, packed_quantity=quantity)
    PackingService.complete_packing(actor=actor, fulfilment=fulfilment)
    fulfilment.refresh_from_db()
    dispatch = DispatchService.create_dispatch(actor=actor, fulfilment=fulfilment)
    DispatchService.mark_ready(actor=actor, dispatch=dispatch)
    DispatchService.mark_in_transit(actor=actor, dispatch=dispatch)
    DispatchService.mark_delivered(actor=actor, dispatch=dispatch)
    dispatch.refresh_from_db()
    order.refresh_from_db()
    return order, dispatch


@pytest.mark.django_db
def test_return_restock_increases_on_hand(tenant, actor, warehouse, product, stock_balance, customer):
    from apps.inventory.models import StockBalance

    order, dispatch = _dispatch_and_deliver(actor, warehouse, product, customer, quantity="5")
    balance = StockBalance.objects.for_tenant(tenant).get(product=product, warehouse=warehouse)
    assert balance.quantity_on_hand == Decimal("95")
    order_line = order.lines.active().first()

    return_order = ReturnRequestService.request_return(
        actor=actor,
        order_id=order.pk,
        lines=[{"order_line_id": order_line.pk, "quantity": "2"}],
        reason=ReturnReason.DAMAGED,
        dispatch_id=dispatch.pk,
    )
    assert return_order.status == ReturnStatus.REQUESTED

    ReturnApprovalService.approve(actor=actor, return_order=return_order)
    return_order.refresh_from_db()
    ReturnReceiptService.receive(actor=actor, return_order=return_order)
    return_order.refresh_from_db()

    line = return_order.lines.active().first()
    ReturnApprovalService.set_line_disposition(actor=actor, return_order=return_order, line=line, disposition=ReturnDisposition.RESTOCK)
    ReturnReversalService.restock(actor=actor, return_order=return_order)

    balance.refresh_from_db()
    assert balance.quantity_on_hand == Decimal("97"), "restock must increase on_hand"


@pytest.mark.django_db
def test_return_write_off_does_not_restock(tenant, actor, warehouse, product, stock_balance, customer):
    from apps.inventory.models import StockBalance

    order, dispatch = _dispatch_and_deliver(actor, warehouse, product, customer, quantity="5")
    balance = StockBalance.objects.for_tenant(tenant).get(product=product, warehouse=warehouse)
    assert balance.quantity_on_hand == Decimal("95")
    order_line = order.lines.active().first()

    return_order = ReturnRequestService.request_return(
        actor=actor,
        order_id=order.pk,
        lines=[{"order_line_id": order_line.pk, "quantity": "2"}],
        reason=ReturnReason.DAMAGED,
        dispatch_id=dispatch.pk,
    )
    ReturnApprovalService.approve(actor=actor, return_order=return_order)
    return_order.refresh_from_db()
    ReturnReceiptService.receive(actor=actor, return_order=return_order)
    return_order.refresh_from_db()

    line = return_order.lines.active().first()
    ReturnApprovalService.set_line_disposition(actor=actor, return_order=return_order, line=line, disposition=ReturnDisposition.SCRAP)
    ReturnReversalService.write_off(actor=actor, return_order=return_order, reason="destroyed")

    balance.refresh_from_db()
    assert balance.quantity_on_hand == Decimal("95"), "write-off must not restore stock"