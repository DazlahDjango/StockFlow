# apps/sales/tests/services/test_reservation_release.py

from decimal import Decimal

import pytest

from apps.sales.constants import ReservationStatus, SalesOrderStatus
from apps.sales.exceptions import ReservationAlreadyReleased
from apps.sales.services.reservation.reservation_creation import ReservationCreationService
from apps.sales.services.reservation.reservation_release import ReservationReleaseService
from apps.sales.tests.factories.sales_order import ConfirmedSalesOrderFactory, ReservedSalesOrderFactory
from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory


def _reserve(sales_actor, sales_tenant, sales_warehouse):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    line = SalesOrderLineFactory(order=order, quantity_ordered=5, warehouse=sales_warehouse)
    reservation = ReservationCreationService.reserve_line(actor=sales_actor, order=order, line=line)
    return order, line, reservation


@pytest.mark.django_db
def test_release_reservation(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order, line, reservation = _reserve(sales_actor, sales_tenant, sales_warehouse)
    released = ReservationReleaseService.release_reservation(actor=sales_actor, reservation=reservation)
    assert released.status == ReservationStatus.RELEASED
    line.refresh_from_db()
    assert line.quantity_reserved == Decimal("0")


@pytest.mark.django_db
def test_release_rejects_already_released(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order, line, reservation = _reserve(sales_actor, sales_tenant, sales_warehouse)
    ReservationReleaseService.release_reservation(actor=sales_actor, reservation=reservation)
    with pytest.raises(ReservationAlreadyReleased):
        ReservationReleaseService.release_reservation(actor=sales_actor, reservation=reservation)


@pytest.mark.django_db
def test_release_order_reservations(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order, line, reservation = _reserve(sales_actor, sales_tenant, sales_warehouse)
    released = ReservationReleaseService.release_order_reservations(actor=sales_actor, order=order, reason="cancelled")
    assert len(released) == 1


@pytest.mark.django_db
def test_release_reverts_order_to_confirmed(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order, line, reservation = _reserve(sales_actor, sales_tenant, sales_warehouse)
    order.refresh_from_db()
    assert order.status == SalesOrderStatus.RESERVED
    ReservationReleaseService.release_reservation(actor=sales_actor, reservation=reservation)
    order.refresh_from_db()
    assert order.status == SalesOrderStatus.CONFIRMED