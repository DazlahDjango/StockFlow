# apps/sales/tests/concurrency/test_dispatch_concurrency.py

"""
Two concurrent dispatches against the same order line must not both issue stock.
The current implementation posts issues with an idempotency key derived from
(dispatch, line), and inventory's IssueService should reject the duplicate.
"""

from decimal import Decimal

import pytest

from apps.sales.services.fulfilment.dispatch import DispatchService
from apps.sales.services.fulfilment.fulfilment_state import FulfilmentStateService
from apps.sales.services.fulfilment.packing import PackingService
from apps.sales.services.fulfilment.picking import PickingService
from apps.sales.services.order.order_confirmation import OrderConfirmationService
from apps.sales.services.order.order_creation import OrderCreationService


def _make_dispatched_ready(actor, warehouse, product, customer):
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
    dispatch.refresh_from_db()
    return dispatch


@pytest.mark.django_db(transaction=True)
def test_two_concurrent_in_transit_calls_do_not_double_post(tenant, actor, warehouse, product, stock_balance, customer, run_concurrent):
    from apps.inventory.models import StockBalance
    dispatch = _make_dispatched_ready(actor, warehouse, product, customer)

    from django.db import connection
    connection.close()

    def call_in_transit():
        from apps.sales.models import Dispatch
        d = Dispatch.objects.for_tenant(tenant).get(pk=dispatch.pk)
        return DispatchService.mark_in_transit(actor=actor, dispatch=d)

    results, errors = run_concurrent([call_in_transit, call_in_transit])

    balance = StockBalance.objects.for_tenant(tenant).get(product=product, warehouse=warehouse)
    assert balance.quantity_on_hand >= Decimal("95"), f"on_hand underflow: {balance.quantity_on_hand}"


@pytest.mark.django_db(transaction=True)
def test_concurrent_mark_delivered_is_idempotent(tenant, actor, warehouse, product, stock_balance, customer, run_concurrent):
    from apps.sales.models import Dispatch
    dispatch = _make_dispatched_ready(actor, warehouse, product, customer)
    DispatchService.mark_in_transit(actor=actor, dispatch=dispatch)

    from django.db import connection
    connection.close()

    def deliver():
        d = Dispatch.objects.for_tenant(tenant).get(pk=dispatch.pk)
        return DispatchService.mark_delivered(actor=actor, dispatch=d)

    results, errors = run_concurrent([deliver, deliver])
    success = sum(1 for e in errors if e is None)
    assert success >= 1
    dispatch.refresh_from_db()
    assert dispatch.status == "delivered"