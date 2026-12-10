# apps/sales/tests/integration/test_purchase_to_sales_flow.py

"""
Purchase-to-sales end-to-end:

1. Stock is loaded into the warehouse (simulating a goods receipt from procurement).
2. A sales order is created against that stock.
3. The order is confirmed and reserved.
4. Stock balance shows reserved quantity reflecting the reservation.

This pins the sales side of the purchase → sale handoff, which is
where procurement hands off goods that sales then consumes.
"""

from decimal import Decimal

import pytest

from apps.sales.constants import ReservationStatus, SalesOrderStatus
from apps.sales.services.order.order_confirmation import OrderConfirmationService
from apps.sales.services.order.order_creation import OrderCreationService
from apps.sales.services.reservation.reservation_creation import ReservationCreationService


@pytest.mark.django_db
def test_purchase_receipt_to_sales_reservation(tenant, actor, warehouse, product, stock_balance, customer):
    stock_assert_before = stock_balance.quantity_on_hand
    assert stock_assert_before == Decimal("100")

    order = OrderCreationService.create_order(
        actor=actor,
        data={},
        customer_id=customer.pk,
        warehouse_id=warehouse.pk,
        currency="USD",
        lines=[{"sku": product.sku, "product": product.pk, "quantity": "5", "unit_price": "20.00"}],
    )
    assert order.status == SalesOrderStatus.DRAFT

    OrderConfirmationService.confirm(actor=actor, order=order, skip_availability=False)
    order.refresh_from_db()
    assert order.status in (SalesOrderStatus.CONFIRMED, SalesOrderStatus.RESERVED, SalesOrderStatus.PARTIALLY_RESERVED)

    from apps.inventory.models import StockBalance
    balance = StockBalance.objects.for_tenant(tenant).get(product=product, warehouse=warehouse)
    assert balance.quantity_on_hand == Decimal("100"), "reservation must not reduce on_hand"
    assert balance.quantity_reserved == Decimal("5"), "reservation must increase reserved"


@pytest.mark.django_db
def test_sales_order_without_stock_fails_without_backorder(tenant, actor, warehouse, product, customer):
    from apps.inventory.models import StockBalance
    StockBalance.objects.for_tenant(tenant).create(
        tenant=tenant, product=product, warehouse=warehouse,
        quantity_on_hand=Decimal("1"), quantity_reserved=Decimal("0"),
    )

    order = OrderCreationService.create_order(
        actor=actor,
        data={},
        customer_id=customer.pk,
        warehouse_id=warehouse.pk,
        currency="USD",
        lines=[{"sku": product.sku, "product": product.pk, "quantity": "5", "unit_price": "20.00"}],
    )

    from apps.sales.exceptions import SalesConflict, InsufficientAvailability
    with pytest.raises((SalesConflict, InsufficientAvailability)):
        OrderConfirmationService.confirm(actor=actor, order=order, skip_availability=False)


@pytest.mark.django_db
def test_reservation_released_returns_stock_to_available(tenant, actor, warehouse, product, stock_balance, customer):
    order = OrderCreationService.create_order(
        actor=actor,
        data={},
        customer_id=customer.pk,
        warehouse_id=warehouse.pk,
        currency="USD",
        lines=[{"sku": product.sku, "product": product.pk, "quantity": "10", "unit_price": "20.00"}],
    )
    OrderConfirmationService.confirm(actor=actor, order=order, skip_availability=False)

    from apps.inventory.models import StockBalance
    balance = StockBalance.objects.for_tenant(tenant).get(product=product, warehouse=warehouse)
    assert balance.quantity_reserved == Decimal("10")

    from apps.sales.models import Reservation
    from apps.sales.services.reservation.reservation_release import ReservationReleaseService
    for reservation in Reservation.objects.for_tenant(tenant).filter(order=order, status=ReservationStatus.ACTIVE):
        ReservationReleaseService.release_reservation(actor=actor, reservation=reservation)

    balance.refresh_from_db()
    assert balance.quantity_reserved == Decimal("0")
    assert balance.quantity_on_hand == Decimal("100")