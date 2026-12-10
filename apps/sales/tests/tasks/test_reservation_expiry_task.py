# apps/sales/tests/tasks/test_reservation_expiry_task.py

import pytest
from django.utils import timezone

from apps.sales.constants import ReservationStatus
from apps.sales.models import Reservation
from apps.sales.tasks.reservation_expiry import (
    expire_due_reservations,
    expire_reservations_for_tenant,
)


@pytest.mark.django_db
def test_expire_due_reservations_expires_expired_only(expired_reservation, active_reservation):
    result = expire_due_reservations()
    assert result["expired"] >= 1
    expired_reservation.refresh_from_db()
    active_reservation.refresh_from_db()
    assert expired_reservation.status == ReservationStatus.EXPIRED
    assert active_reservation.status == ReservationStatus.ACTIVE


@pytest.mark.django_db
def test_expire_due_reservations_scoped_to_tenant(expired_reservation, tenant, other_tenant):
    from apps.sales.tests.factories.reservation import ReservationFactory
    from apps.sales.tests.factories.sales_order import ConfirmedSalesOrderFactory
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory

    other_warehouse = __import__("apps.warehouse.models", fromlist=["Warehouse"]).Warehouse.objects.create(
        tenant=other_tenant, code="WH-TASK-OTHER", slug="tasks-other-warehouse",
        name="Other WH", status="active", created_by=other_tenant.owner, updated_by=other_tenant.owner,
    )
    other_order = ConfirmedSalesOrderFactory(tenant=other_tenant, warehouse=other_warehouse)
    other_line = SalesOrderLineFactory(order=other_order, warehouse=other_warehouse, quantity_ordered=3)
    other_reservation = ReservationFactory(
        order=other_order,
        line=other_line,
        status=ReservationStatus.ACTIVE,
        expires_at=timezone.now() - timezone.timedelta(hours=1),
    )

    expire_reservations_for_tenant(tenant_id=tenant.pk)

    expired_reservation.refresh_from_db()
    other_reservation.refresh_from_db()
    assert expired_reservation.status == ReservationStatus.EXPIRED
    assert other_reservation.status == ReservationStatus.ACTIVE


@pytest.mark.django_db
def test_expire_reservations_for_tenant_returns_count(expired_reservation, tenant):
    result = expire_reservations_for_tenant(tenant_id=tenant.pk)
    assert result["expired"] >= 1
    assert str(result["tenant_id"]) == str(tenant.pk)


@pytest.mark.django_db
def test_expire_reservations_for_tenant_requires_tenant_id():
    with pytest.raises(ValueError):
        expire_reservations_for_tenant(tenant_id=None)


@pytest.mark.django_db
def test_expire_due_reservations_does_not_expire_already_terminal(tenant, owner, warehouse, customer):
    from apps.sales.tests.factories.reservation import ReservationFactory
    from apps.sales.tests.factories.sales_order import ConfirmedSalesOrderFactory
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory

    order = ConfirmedSalesOrderFactory(tenant=tenant, warehouse=warehouse, customer=customer)
    line = SalesOrderLineFactory(order=order, warehouse=warehouse, quantity_ordered=5)
    terminal = ReservationFactory(
        order=order,
        line=line,
        status=ReservationStatus.RELEASED,
        expires_at=timezone.now() - timezone.timedelta(hours=1),
    )

    expire_due_reservations()
    terminal.refresh_from_db()
    assert terminal.status == ReservationStatus.RELEASED


@pytest.mark.django_db
def test_expire_due_reservations_skips_suspended_tenants(expired_reservation, tenant):
    from apps.tenants.models import Tenant

    Tenant.objects.filter(pk=tenant.pk).update(status="suspended")
    result = expire_due_reservations(tenant_id=tenant.pk)
    expired_reservation.refresh_from_db()
    assert expired_reservation.status == ReservationStatus.ACTIVE
    assert result["expired"] == 0


@pytest.mark.django_db
def test_expire_due_reservations_skips_no_expiry_set(active_reservation):
    result = expire_due_reservations()
    active_reservation.refresh_from_db()
    assert active_reservation.status == ReservationStatus.ACTIVE
    assert result["expired"] == 0