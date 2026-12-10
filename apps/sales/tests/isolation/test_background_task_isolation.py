# apps/sales/tests/isolation/test_background_task_isolation.py

import pytest


@pytest.mark.django_db
def test_reservation_expiry_task_scoped_by_tenant(tenant_a, tenant_b, reservation_a, reservation_b):
    from django.utils import timezone
    from apps.sales.constants import ReservationStatus
    from apps.sales.models import Reservation
    from apps.sales.services.reservation.reservation_expiry import ReservationExpiryService

    past = timezone.now() - timezone.timedelta(hours=1)
    Reservation.objects.filter(pk=reservation_a.pk).update(expires_at=past)
    Reservation.objects.filter(pk=reservation_b.pk).update(expires_at=past)

    ReservationExpiryService.expire_reservations_for_tenant(tenant_id=tenant_a.pk, actor=None)

    reservation_a.refresh_from_db()
    reservation_b.refresh_from_db()
    assert reservation_a.status == ReservationStatus.EXPIRED
    assert reservation_b.status in (ReservationStatus.ACTIVE, ReservationStatus.PARTIALLY_CONSUMED)


@pytest.mark.django_db
def test_order_expiry_task_scoped_by_tenant(tenant_a, tenant_b, order_a, order_b):
    from django.utils import timezone
    from apps.sales.models import SalesOrder
    past = timezone.now() - timezone.timedelta(hours=1)
    SalesOrder.objects.filter(pk=order_a.pk).update(status="confirmed", expires_at=past)
    SalesOrder.objects.filter(pk=order_b.pk).update(status="confirmed", expires_at=past)

    from apps.sales.tasks.order_lifecycle import expire_due_orders
    expire_due_orders(tenant_id=tenant_a.pk)

    order_a.refresh_from_db()
    order_b.refresh_from_db()
    assert order_a.status == "expired"
    assert order_b.status == "confirmed"


@pytest.mark.django_db
def test_task_does_not_run_when_tenant_inactive(tenant_a, reservation_a):
    from django.utils import timezone
    from apps.tenants.models import Tenant
    from apps.sales.constants import ReservationStatus
    from apps.sales.tasks.reservation_expiry import expire_due_reservations

    past = timezone.now() - timezone.timedelta(hours=1)
    from apps.sales.models import Reservation
    Reservation.objects.filter(pk=reservation_a.pk).update(expires_at=past)
    Tenant.objects.filter(pk=tenant_a.pk).update(status="suspended")

    expire_due_reservations(tenant_id=tenant_a.pk)

    reservation_a.refresh_from_db()
    assert reservation_a.status in (ReservationStatus.ACTIVE, ReservationStatus.PARTIALLY_CONSUMED)