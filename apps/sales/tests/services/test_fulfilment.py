# apps/sales/tests/services/test_fulfilment.py

from decimal import Decimal

import pytest

from apps.sales.constants import FulfilmentStatus, SalesOrderLineStatus, SalesOrderStatus
from apps.sales.exceptions import FulfilmentNotMutable, SalesValidationError
from apps.sales.services.fulfilment.fulfilment_state import FulfilmentStateService
from apps.sales.services.fulfilment.packing import PackingService
from apps.sales.services.fulfilment.picking import PickingService
from apps.sales.tests.factories.sales_order import ReservedSalesOrderFactory
from apps.sales.tests.factories.sales_order_line import ReservedSalesOrderLineFactory


def _order_with_reserved_line(sales_tenant, sales_warehouse):
    order = ReservedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    ReservedSalesOrderLineFactory(order=order, warehouse=sales_warehouse, quantity_ordered=5, quantity_reserved=5)
    return order


@pytest.mark.django_db
def test_create_fulfilment(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = _order_with_reserved_line(sales_tenant, sales_warehouse)
    fulfilment = FulfilmentStateService.create_fulfilment(actor=sales_actor, order=order)
    assert fulfilment.pk is not None
    assert fulfilment.status == FulfilmentStatus.PENDING


@pytest.mark.django_db
def test_create_rejects_order_without_reserved_lines(sales_actor, sales_tenant, sales_warehouse):
    from apps.sales.tests.factories.sales_order import ConfirmedSalesOrderFactory
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory
    SalesOrderLineFactory(order=order, warehouse=sales_warehouse, status=SalesOrderLineStatus.PENDING)
    with pytest.raises(Exception):
        FulfilmentStateService.create_fulfilment(actor=sales_actor, order=order)


@pytest.mark.django_db
def test_picking_lifecycle(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = _order_with_reserved_line(sales_tenant, sales_warehouse)
    fulfilment = FulfilmentStateService.create_fulfilment(actor=sales_actor, order=order)
    picked = PickingService.start_picking(actor=sales_actor, fulfilment=fulfilment)
    assert picked.status == FulfilmentStatus.PICKING
    PickingService.record_pick(actor=sales_actor, fulfilment=picked, picked_quantity=5)
    completed = PickingService.complete_picking(actor=sales_actor, fulfilment=picked)
    assert completed.status == FulfilmentStatus.PICKED


@pytest.mark.django_db
def test_packing_lifecycle(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = _order_with_reserved_line(sales_tenant, sales_warehouse)
    fulfilment = FulfilmentStateService.create_fulfilment(actor=sales_actor, order=order)
    PickingService.start_picking(actor=sales_actor, fulfilment=fulfilment)
    PickingService.record_pick(actor=sales_actor, fulfilment=fulfilment, picked_quantity=5)
    PickingService.complete_picking(actor=sales_actor, fulfilment=fulfilment)
    PackingService.start_packing(actor=sales_actor, fulfilment=fulfilment)
    PackingService.record_pack(actor=sales_actor, fulfilment=fulfilment, packed_quantity=5)
    ready = PackingService.complete_packing(actor=sales_actor, fulfilment=fulfilment)
    assert ready.status == FulfilmentStatus.READY_FOR_DISPATCH


@pytest.mark.django_db
def test_complete_picking_rejects_zero(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = _order_with_reserved_line(sales_tenant, sales_warehouse)
    fulfilment = FulfilmentStateService.create_fulfilment(actor=sales_actor, order=order)
    PickingService.start_picking(actor=sales_actor, fulfilment=fulfilment)
    with pytest.raises(SalesValidationError):
        PickingService.complete_picking(actor=sales_actor, fulfilment=fulfilment)


@pytest.mark.django_db
def test_cancel_picking_requires_reason(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = _order_with_reserved_line(sales_tenant, sales_warehouse)
    fulfilment = FulfilmentStateService.create_fulfilment(actor=sales_actor, order=order)
    with pytest.raises(SalesValidationError):
        PickingService.cancel_picking(actor=sales_actor, fulfilment=fulfilment, reason="")


@pytest.mark.django_db
def test_fail_packing_requires_reason(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = _order_with_reserved_line(sales_tenant, sales_warehouse)
    fulfilment = FulfilmentStateService.create_fulfilment(actor=sales_actor, order=order)
    PickingService.start_picking(actor=sales_actor, fulfilment=fulfilment)
    with pytest.raises(SalesValidationError):
        PackingService.fail_packing(actor=sales_actor, fulfilment=fulfilment, reason="")