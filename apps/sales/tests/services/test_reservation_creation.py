# apps/sales/tests/services/test_reservation_creation.py

from decimal import Decimal

import pytest

from apps.sales.constants import ReservationStatus, SalesOrderStatus
from apps.sales.exceptions import InsufficientReservation, SalesValidationError
from apps.sales.services.reservation.reservation_creation import ReservationCreationService
from apps.sales.tests.factories.sales_order import ConfirmedSalesOrderFactory
from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory


@pytest.mark.django_db
def test_reserve_line_creates_reservation(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    line = SalesOrderLineFactory(order=order, quantity_ordered=5, warehouse=sales_warehouse)
    reservation = ReservationCreationService.reserve_line(actor=sales_actor, order=order, line=line, quantity=3)
    assert reservation.status == ReservationStatus.ACTIVE
    assert reservation.quantity_reserved == Decimal("3")
    line.refresh_from_db()
    assert line.quantity_reserved == Decimal("3")


@pytest.mark.django_db
def test_reserve_line_rejects_excess_quantity(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    line = SalesOrderLineFactory(order=order, quantity_ordered=5, warehouse=sales_warehouse)
    with pytest.raises(InsufficientReservation):
        ReservationCreationService.reserve_line(actor=sales_actor, order=order, line=line, quantity=10)


@pytest.mark.django_db
def test_reserve_line_rejects_non_reservable_order(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    from apps.sales.tests.factories.sales_order import SalesOrderFactory
    order = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.DRAFT, warehouse=sales_warehouse)
    line = SalesOrderLineFactory(order=order, quantity_ordered=5, warehouse=sales_warehouse)
    with pytest.raises(Exception):
        ReservationCreationService.reserve_line(actor=sales_actor, order=order, line=line, quantity=1)


@pytest.mark.django_db
def test_reserve_order_reserves_all_lines(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    from apps.inventory.tests.factories import StockBalanceFactory

    order = ConfirmedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    lines = [
        SalesOrderLineFactory(order=order, quantity_ordered=5, warehouse=sales_warehouse),
        SalesOrderLineFactory(order=order, quantity_ordered=3, warehouse=sales_warehouse),
    ]
    for line in lines:
        StockBalanceFactory(
            tenant=sales_tenant,
            product=line.product,
            warehouse=sales_warehouse,
            quantity_on_hand=line.quantity_ordered,
        )
    created = ReservationCreationService.reserve_order(actor=sales_actor, order=order)
    assert len(created) == 2


@pytest.mark.django_db
def test_reserve_order_marks_order_reserved(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    from apps.inventory.tests.factories import StockBalanceFactory

    order = ConfirmedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    line = SalesOrderLineFactory(order=order, quantity_ordered=5, warehouse=sales_warehouse)
    StockBalanceFactory(
        tenant=sales_tenant,
        product=line.product,
        warehouse=sales_warehouse,
        quantity_on_hand=line.quantity_ordered,
    )
    ReservationCreationService.reserve_order(actor=sales_actor, order=order)
    order.refresh_from_db()
    assert order.status == SalesOrderStatus.RESERVED


@pytest.mark.django_db
def test_reserve_on_policy_skips_manual(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse, reservation_policy="manual")
    SalesOrderLineFactory(order=order, quantity_ordered=5, warehouse=sales_warehouse)
    created = ReservationCreationService.reserve_on_policy(actor=sales_actor, order=order)
    assert created == []