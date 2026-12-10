# apps/sales/tests/integration/test_sales_to_dispatch_flow.py

"""
Sales → dispatch end-to-end:

1. Order is created, confirmed, reserved.
2. Fulfilment is created, picked, packed.
3. Dispatch is created and marked in-transit.
4. This posts an inventory ISSUE, reducing on-hand stock.
5. Marking delivered completes the order.
6. Failure after in-transit reverses the issue.
"""

from decimal import Decimal

import pytest

from apps.sales.constants import DispatchStatus, ReservationStatus, SalesOrderStatus
from apps.sales.services.fulfilment.dispatch import DispatchService
from apps.sales.services.fulfilment.fulfilment_state import FulfilmentStateService
from apps.sales.services.fulfilment.packing import PackingService
from apps.sales.services.fulfilment.picking import PickingService
from apps.sales.services.order.order_confirmation import OrderConfirmationService
from apps.sales.services.order.order_creation import OrderCreationService


def _prepare_order(actor, tenant, warehouse, product, customer, quantity="10"):
    order = OrderCreationService.create_order(
        actor=actor,
        data={},
        customer_id=customer.pk,
        warehouse_id=warehouse.pk,
        currency="USD",
        lines=[{"sku": product.sku, "product": product.pk, "quantity": quantity, "unit_price": "20.00"}],
    )
    OrderConfirmationService.confirm(actor=actor, order=order, skip_availability=False)
    return order


@pytest.mark.django_db
def test_full_dispatch_flow_reduces_on_hand(tenant, actor, warehouse, product, stock_balance, customer):
    from apps.inventory.models import StockBalance

    order = _prepare_order(actor, tenant, warehouse, product, customer, quantity="5")
    from apps.sales.models import Reservation
    reservations = Reservation.objects.for_tenant(tenant).filter(order=order)
    assert reservations.filter(status=ReservationStatus.ACTIVE).count() >= 1

    balance = StockBalance.objects.for_tenant(tenant).get(product=product, warehouse=warehouse)
    assert balance.quantity_on_hand == Decimal("100")
    assert balance.quantity_reserved == Decimal("5")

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

    balance.refresh_from_db()
    assert balance.quantity_on_hand == Decimal("95"), "issue must reduce on_hand by dispatched quantity"
    assert balance.quantity_reserved == Decimal("0"), "issue must consume the reservation"
    reservation = reservations.get()
    assert reservation.status == ReservationStatus.CONSUMED
    assert reservation.quantity_consumed == Decimal("5")

    DispatchService.mark_delivered(actor=actor, dispatch=dispatch)
    dispatch.refresh_from_db()
    order.refresh_from_db()
    assert dispatch.status == DispatchStatus.DELIVERED
    assert order.status == SalesOrderStatus.COMPLETED


@pytest.mark.django_db
def test_dispatch_failed_after_in_transit_reverses_stock(tenant, actor, warehouse, product, stock_balance, customer):
    from apps.inventory.models import StockBalance

    order = _prepare_order(actor, tenant, warehouse, product, customer, quantity="5")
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

    balance = StockBalance.objects.for_tenant(tenant).get(product=product, warehouse=warehouse)
    assert balance.quantity_on_hand == Decimal("95")

    DispatchService.mark_failed(actor=actor, dispatch=dispatch, reason="carrier lost")
    dispatch.refresh_from_db()
    balance.refresh_from_db()
    assert dispatch.status == DispatchStatus.FAILED
    assert balance.quantity_on_hand == Decimal("100"), "reverse must restore on_hand"


@pytest.mark.django_db
def test_multiple_lines_dispatch_all_post_issues(tenant, actor, warehouse, product, stock_balance, customer, owner, unit_of_measure, category):
    from decimal import Decimal
    from apps.catalog.constants import CatalogStatus, ProductLifecycleStage
    from apps.catalog.models import Product
    from apps.inventory.models import StockBalance

    product2 = Product.objects.create(
        tenant=tenant, category=category, unit_of_measure=unit_of_measure,
        sku="INT-SKU-0002", name="Integration Product 2",
        status=CatalogStatus.ACTIVE, lifecycle_stage=ProductLifecycleStage.ACTIVE,
        is_stock_tracked=True, is_sellable=True, is_purchasable=True,
        created_by=owner, updated_by=owner,
    )
    StockBalance.objects.for_tenant(tenant).create(
        tenant=tenant, product=product2, warehouse=warehouse,
        quantity_on_hand=Decimal("50"), quantity_reserved=Decimal("0"),
    )

    order = OrderCreationService.create_order(
        actor=actor,
        data={},
        customer_id=customer.pk,
        warehouse_id=warehouse.pk,
        currency="USD",
        lines=[
            {"sku": product.sku, "product": product.pk, "quantity": "3", "unit_price": "20.00"},
            {"sku": product2.sku, "product": product2.pk, "quantity": "4", "unit_price": "30.00"},
        ],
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

    b1 = StockBalance.objects.for_tenant(tenant).get(product=product, warehouse=warehouse)
    b2 = StockBalance.objects.for_tenant(tenant).get(product=product2, warehouse=warehouse)
    assert b1.quantity_on_hand == Decimal("97")
    assert b2.quantity_on_hand == Decimal("46")