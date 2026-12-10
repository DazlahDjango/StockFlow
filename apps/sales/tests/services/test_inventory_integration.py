# apps/sales/tests/services/test_inventory_integration.py

from decimal import Decimal

import pytest

from apps.sales.constants import DispatchStatus, ReservationStatus
from apps.sales.services.fulfilment.dispatch import DispatchService
from apps.sales.services.fulfilment.fulfilment_state import FulfilmentStateService
from apps.sales.services.fulfilment.packing import PackingService
from apps.sales.services.fulfilment.picking import PickingService
from apps.sales.services.reservation.reservation_creation import ReservationCreationService
from apps.sales.tests.factories.sales_order import ConfirmedSalesOrderFactory, ReservedSalesOrderFactory
from apps.sales.tests.factories.sales_order_line import ReservedSalesOrderLineFactory, SalesOrderLineFactory


@pytest.mark.django_db
def test_reservation_calls_inventory_create(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    line = SalesOrderLineFactory(order=order, warehouse=sales_warehouse, quantity_ordered=3)
    ReservationCreationService.reserve_line(actor=sales_actor, order=order, line=line, quantity=2)
    assert stub_inventory_services.filter("create_reservation")


@pytest.mark.django_db
def test_release_calls_inventory_release(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    line = SalesOrderLineFactory(order=order, warehouse=sales_warehouse, quantity_ordered=3)
    from apps.sales.services.reservation.reservation_release import ReservationReleaseService
    reservation = ReservationCreationService.reserve_line(actor=sales_actor, order=order, line=line, quantity=2)
    ReservationReleaseService.release_reservation(actor=sales_actor, reservation=reservation)
    assert stub_inventory_services.filter("release_reservation")


@pytest.mark.django_db
def test_dispatch_in_transit_calls_inventory_issue(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = ReservedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    ReservedSalesOrderLineFactory(order=order, warehouse=sales_warehouse, quantity_ordered=3, quantity_reserved=3)
    fulfilment = FulfilmentStateService.create_fulfilment(actor=sales_actor, order=order)
    PickingService.start_picking(actor=sales_actor, fulfilment=fulfilment)
    PickingService.record_pick(actor=sales_actor, fulfilment=fulfilment, picked_quantity=3)
    PickingService.complete_picking(actor=sales_actor, fulfilment=fulfilment)
    PackingService.start_packing(actor=sales_actor, fulfilment=fulfilment)
    PackingService.record_pack(actor=sales_actor, fulfilment=fulfilment, packed_quantity=3)
    PackingService.complete_packing(actor=sales_actor, fulfilment=fulfilment)
    fulfilment.refresh_from_db()
    dispatch = DispatchService.create_dispatch(actor=sales_actor, fulfilment=fulfilment)
    stub_inventory_services.calls.clear()
    DispatchService.mark_in_transit(actor=sales_actor, dispatch=dispatch)
    assert stub_inventory_services.filter("IssueService.post")