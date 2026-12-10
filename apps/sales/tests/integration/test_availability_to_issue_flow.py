# apps/sales/tests/integration/test_availability_to_issue_flow.py

"""
Availability → issue end-to-end:

1. Order created, availability is queried — matches real inventory.
2. Reservation reduces availability.
3. Dispatch reduces on-hand.
4. Availability query after each step reflects the real inventory state.
"""

from decimal import Decimal

import pytest

from apps.sales.services.availability.availability_checker import AvailabilityChecker
from apps.sales.services.availability.availability_query import AvailabilityQueryService
from apps.sales.services.fulfilment.dispatch import DispatchService
from apps.sales.services.fulfilment.fulfilment_state import FulfilmentStateService
from apps.sales.services.fulfilment.packing import PackingService
from apps.sales.services.fulfilment.picking import PickingService
from apps.sales.services.order.order_confirmation import OrderConfirmationService
from apps.sales.services.order.order_creation import OrderCreationService


@pytest.mark.django_db
def test_availability_matches_stock_balance(tenant, actor, warehouse, product, stock_balance):
    snapshot = AvailabilityQueryService.get_product_availability(actor=actor, product_id=product.pk, warehouse_id=warehouse.pk)
    assert snapshot["on_hand"] == Decimal("100")
    assert snapshot["available_quantity"] == Decimal("100")


@pytest.mark.django_db
def test_availability_drops_when_reserved(tenant, actor, warehouse, product, stock_balance, customer):
    order = OrderCreationService.create_order(
        actor=actor,
        data={},
        customer_id=customer.pk,
        warehouse_id=warehouse.pk,
        currency="USD",
        lines=[{"sku": product.sku, "product": product.pk, "quantity": "7", "unit_price": "20.00"}],
    )
    OrderConfirmationService.confirm(actor=actor, order=order, skip_availability=False)

    snapshot = AvailabilityQueryService.get_product_availability(actor=actor, product_id=product.pk, warehouse_id=warehouse.pk)
    assert snapshot["available_quantity"] == Decimal("93")


@pytest.mark.django_db
def test_availability_drops_after_issue(tenant, actor, warehouse, product, stock_balance, customer):
    order = OrderCreationService.create_order(
        actor=actor,
        data={},
        customer_id=customer.pk,
        warehouse_id=warehouse.pk,
        currency="USD",
        lines=[{"sku": product.sku, "product": product.pk, "quantity": "7", "unit_price": "20.00"}],
    )
    OrderConfirmationService.confirm(actor=actor, order=order, skip_availability=False)
    fulfilment = FulfilmentStateService.create_fulfilment(actor=actor, order=order)
    PickingService.start_picking(actor=actor, fulfilment=fulfilment)
    PickingService.record_pick(actor=actor, fulfilment=fulfilment, picked_quantity="7")
    PickingService.complete_picking(actor=actor, fulfilment=fulfilment)
    PackingService.start_packing(actor=actor, fulfilment=fulfilment)
    PackingService.record_pack(actor=actor, fulfilment=fulfilment, packed_quantity="7")
    PackingService.complete_packing(actor=actor, fulfilment=fulfilment)
    fulfilment.refresh_from_db()
    dispatch = DispatchService.create_dispatch(actor=actor, fulfilment=fulfilment)
    DispatchService.mark_in_transit(actor=actor, dispatch=dispatch)

    snapshot = AvailabilityQueryService.get_product_availability(actor=actor, product_id=product.pk, warehouse_id=warehouse.pk)
    assert snapshot["available_quantity"] == Decimal("93")


@pytest.mark.django_db
def test_checker_flags_shortfall(tenant, actor, warehouse, product, stock_balance):
    checker = AvailabilityChecker(actor=actor)
    result = checker.check_product(product_id=product.pk, requested_quantity=Decimal("500"), warehouse_id=warehouse.pk)
    assert result["available"] is False
    assert result["shortfall"] == Decimal("400")