# apps/sales/tests/unit/test_reservation.py

import pytest
from django.utils import timezone

from apps.sales.constants import ReservationStatus
from apps.sales.models import Reservation
from apps.sales.tests.factories.reservation import (
    ExpiredReservationFactory,
    ReleasedReservationFactory,
    ReservationFactory,
)


@pytest.mark.django_db
def test_reservation_created_with_active_status(sales_order):
    reservation = ReservationFactory(order=sales_order)
    assert reservation.pk is not None
    assert reservation.status == ReservationStatus.ACTIVE
    assert reservation.quantity_reserved > 0
    assert reservation.quantity_consumed == 0
    assert reservation.quantity_released == 0


@pytest.mark.django_db
def test_reservation_negative_quantity_rejected(sales_order):
    from django.db import IntegrityError
    with pytest.raises(IntegrityError):
        ReservationFactory(order=sales_order, quantity_reserved=-1)


@pytest.mark.django_db
def test_active_scope_returns_only_active(sales_order):
    active = ReservationFactory(order=sales_order, status=ReservationStatus.ACTIVE)
    expired = ExpiredReservationFactory(order=sales_order)
    qs = Reservation.objects.for_tenant(sales_order.tenant).active()
    ids = set(qs.values_list("pk", flat=True))
    assert active.pk in ids
    assert expired.pk not in ids


@pytest.mark.django_db
def test_terminal_scope_returns_terminal_states(sales_order):
    released = ReleasedReservationFactory(order=sales_order)
    active = ReservationFactory(order=sales_order, status=ReservationStatus.ACTIVE)
    qs = Reservation.objects.for_tenant(sales_order.tenant).terminal()
    ids = set(qs.values_list("pk", flat=True))
    assert released.pk in ids
    assert active.pk not in ids


@pytest.mark.django_db
def test_expiring_before_filters_correctly(sales_order):
    soon = ReservationFactory(
        order=sales_order,
        expires_at=timezone.now() + timezone.timedelta(minutes=10),
    )
    later = ReservationFactory(
        order=sales_order,
        expires_at=timezone.now() + timezone.timedelta(days=10),
    )
    qs = Reservation.objects.for_tenant(sales_order.tenant).expiring_before(timezone.now() + timezone.timedelta(hours=1))
    ids = set(qs.values_list("pk", flat=True))
    assert soon.pk in ids
    assert later.pk not in ids


@pytest.mark.django_db
def test_expired_by_ttl_returns_only_expired_actives(sales_order):
    stale = ReservationFactory(
        order=sales_order,
        status=ReservationStatus.ACTIVE,
        expires_at=timezone.now() - timezone.timedelta(hours=1),
    )
    fresh = ReservationFactory(order=sales_order, status=ReservationStatus.ACTIVE)
    qs = Reservation.objects.for_tenant(sales_order.tenant).expired_by_ttl()
    ids = set(qs.values_list("pk", flat=True))
    assert stale.pk in ids
    assert fresh.pk not in ids


@pytest.mark.django_db
def test_by_order_scopes_to_order(sales_order, other_sales_order):
    mine = ReservationFactory(order=sales_order)
    other = ReservationFactory(order=other_sales_order)
    ids = set(Reservation.objects.for_tenant(sales_order.tenant).by_order(sales_order).values_list("pk", flat=True))
    assert mine.pk in ids
    assert other.pk not in ids


@pytest.mark.django_db
def test_for_tenant_excludes_soft_deleted(sales_order):
    live = ReservationFactory(order=sales_order)
    dead = ReservationFactory(order=sales_order)
    dead.soft_delete()
    ids = set(Reservation.objects.for_tenant(sales_order.tenant).values_list("pk", flat=True))
    assert live.pk in ids
    assert dead.pk not in ids


@pytest.mark.django_db
def test_ordered_by_expiry_orders_earliest_first(sales_order):
    later = ReservationFactory(order=sales_order, expires_at=timezone.now() + timezone.timedelta(days=2))
    sooner = ReservationFactory(order=sales_order, expires_at=timezone.now() + timezone.timedelta(days=1))
    qs = list(Reservation.objects.for_tenant(sales_order.tenant).ordered_by_expiry().values_list("pk", flat=True))
    assert qs.index(sooner.pk) < qs.index(later.pk)