# apps/sales/tests/services/test_reservation_expiry.py

from decimal import Decimal

import pytest
from django.utils import timezone

from apps.sales.constants import ReservationStatus, SalesOrderStatus
from apps.sales.services.reservation.reservation_creation import ReservationCreationService
from apps.sales.services.reservation.reservation_expiry import ReservationExpiryService
from apps.sales.tests.factories.reservation import ReservationFactory
from apps.sales.tests.factories.sales_order import ConfirmedSalesOrderFactory
from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory


@pytest.mark.django_db
def test_expire_reservation(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    line = SalesOrderLineFactory(order=order, quantity_ordered=5, warehouse=sales_warehouse)
    reservation = ReservationCreationService.reserve_line(actor=sales_actor, order=order, line=line, expires_at=timezone.now() - timezone.timedelta(hours=1))
    expired = ReservationExpiryService.expire_reservation(reservation=reservation, actor=sales_actor)
    assert expired.status == ReservationStatus.EXPIRED
    line.refresh_from_db()
    assert line.quantity_reserved == Decimal("0")


@pytest.mark.django_db
def test_expire_tenant_batch(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    line = SalesOrderLineFactory(order=order, quantity_ordered=5, warehouse=sales_warehouse)
    ReservationCreationService.reserve_line(actor=sales_actor, order=order, line=line, expires_at=timezone.now() - timezone.timedelta(hours=1))
    expired = ReservationExpiryService.expire_reservations_for_tenant(tenant_id=sales_tenant.pk, actor=sales_actor)
    assert len(expired) >= 1


@pytest.mark.django_db
def test_count_expired(sales_actor, sales_tenant, sales_warehouse, stub_inventory_services):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant, warehouse=sales_warehouse)
    line = SalesOrderLineFactory(order=order, quantity_ordered=5, warehouse=sales_warehouse)
    ReservationCreationService.reserve_line(actor=sales_actor, order=order, line=line, expires_at=timezone.now() - timezone.timedelta(hours=1))
    count = ReservationExpiryService.count_expired_for_tenant(tenant_id=sales_tenant.pk)
    assert count >= 1


@pytest.mark.django_db
def test_expire_skips_terminal(sales_actor, sales_order):
    reservation = ReservationFactory(order=sales_order, status=ReservationStatus.RELEASED)
    result = ReservationExpiryService.expire_reservation(reservation=reservation, actor=sales_actor)
    assert result.status == ReservationStatus.RELEASED