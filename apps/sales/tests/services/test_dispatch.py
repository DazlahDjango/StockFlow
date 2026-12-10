# apps/sales/tests/services/test_dispatch.py

from decimal import Decimal

import pytest

from apps.sales.constants import DispatchStatus, FulfilmentStatus
from apps.sales.exceptions import DispatchNotMutable, SalesValidationError
from apps.sales.services.fulfilment.dispatch import DispatchService
from apps.sales.services.fulfilment.fulfilment_reversal import FulfilmentReversalService
from apps.sales.services.fulfilment.fulfilment_state import FulfilmentStateService
from apps.sales.services.fulfilment.packing import PackingService
from apps.sales.services.fulfilment.picking import PickingService
from apps.sales.tests.factories.sales_order import ReservedSalesOrderFactory
from apps.sales.tests.factories.sales_order_line import ReservedSalesOrderLineFactory


def _ready_fulfilment(sales_actor, sales_tenant, sales_warehouse):
    order = ReservedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    ReservedSalesOrderLineFactory(order=order, warehouse=sales_warehouse, quantity_ordered=5, quantity_reserved=5)
    fulfilment = FulfilmentStateService.create_fulfilment(actor=sales_actor, order=order)
    PickingService.start_picking(actor=sales_actor, fulfilment=fulfilment)
    PickingService.record_pick(actor=sales_actor, fulfilment=fulfilment, picked_quantity=5)
    PickingService.complete_picking(actor=sales_actor, fulfilment=fulfilment)
    PackingService.start_packing(actor=sales_actor, fulfilment=fulfilment)
    PackingService.record_pack(actor=sales_actor, fulfilment=fulfilment, packed_quantity=5)
    PackingService.complete_packing(actor=sales_actor, fulfilment=fulfilment)
    fulfilment.refresh_from_db()
    return fulfilment


@pytest.mark.django_db
def test_create_dispatch(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    fulfilment = _ready_fulfilment(sales_actor, sales_tenant, sales_warehouse)
    dispatch = DispatchService.create_dispatch(actor=sales_actor, fulfilment=fulfilment, carrier="DHL", tracking_number="TRACK-1")
    assert dispatch.pk is not None
    assert dispatch.status == DispatchStatus.DRAFT
    fulfilment.refresh_from_db()
    assert fulfilment.dispatch_id == dispatch.pk


@pytest.mark.django_db
def test_create_rejects_when_not_ready(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = ReservedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    ReservedSalesOrderLineFactory(order=order, warehouse=sales_warehouse, quantity_ordered=5, quantity_reserved=5)
    fulfilment = FulfilmentStateService.create_fulfilment(actor=sales_actor, order=order)
    with pytest.raises(Exception):
        DispatchService.create_dispatch(actor=sales_actor, fulfilment=fulfilment)


@pytest.mark.django_db
def test_dispatch_lifecycle(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    fulfilment = _ready_fulfilment(sales_actor, sales_tenant, sales_warehouse)
    dispatch = DispatchService.create_dispatch(actor=sales_actor, fulfilment=fulfilment)
    DispatchService.mark_ready(actor=sales_actor, dispatch=dispatch)
    dispatch.refresh_from_db()
    assert dispatch.status == DispatchStatus.READY
    DispatchService.mark_in_transit(actor=sales_actor, dispatch=dispatch)
    dispatch.refresh_from_db()
    assert dispatch.status == DispatchStatus.IN_TRANSIT
    assert stub_inventory_services.filter("IssueService.post")


@pytest.mark.django_db
def test_mark_delivered(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    fulfilment = _ready_fulfilment(sales_actor, sales_tenant, sales_warehouse)
    dispatch = DispatchService.create_dispatch(actor=sales_actor, fulfilment=fulfilment)
    DispatchService.mark_in_transit(actor=sales_actor, dispatch=dispatch)
    DispatchService.mark_delivered(actor=sales_actor, dispatch=dispatch)
    dispatch.refresh_from_db()
    assert dispatch.status == DispatchStatus.DELIVERED


@pytest.mark.django_db
def test_mark_failed_reverses_stock(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    fulfilment = _ready_fulfilment(sales_actor, sales_tenant, sales_warehouse)
    dispatch = DispatchService.create_dispatch(actor=sales_actor, fulfilment=fulfilment)
    DispatchService.mark_in_transit(actor=sales_actor, dispatch=dispatch)
    DispatchService.mark_failed(actor=sales_actor, dispatch=dispatch, reason="carrier lost")
    assert stub_inventory_services.filter("ReversalService.reverse_movement")


@pytest.mark.django_db
def test_cancel_requires_reason(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    fulfilment = _ready_fulfilment(sales_actor, sales_tenant, sales_warehouse)
    dispatch = DispatchService.create_dispatch(actor=sales_actor, fulfilment=fulfilment)
    with pytest.raises(SalesValidationError):
        DispatchService.cancel_dispatch(actor=sales_actor, dispatch=dispatch, reason="")


@pytest.mark.django_db
def test_cancel_after_delivery_rejected(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    fulfilment = _ready_fulfilment(sales_actor, sales_tenant, sales_warehouse)
    dispatch = DispatchService.create_dispatch(actor=sales_actor, fulfilment=fulfilment)
    DispatchService.mark_in_transit(actor=sales_actor, dispatch=dispatch)
    DispatchService.mark_delivered(actor=sales_actor, dispatch=dispatch)
    from apps.sales.exceptions import DispatchAlreadyCompleted
    with pytest.raises(DispatchAlreadyCompleted):
        DispatchService.cancel_dispatch(actor=sales_actor, dispatch=dispatch, reason="late cancel")