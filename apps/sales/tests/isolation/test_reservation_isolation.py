# apps/sales/tests/isolation/test_reservation_isolation.py

import pytest

from apps.sales.models import Reservation
from apps.sales.selectors.reservation import ReservationSelector


@pytest.mark.django_db
def test_reservations_isolated_by_tenant(tenant_a, tenant_b, reservation_a, reservation_b):
    a_ids = set(Reservation.objects.for_tenant(tenant_a).values_list("pk", flat=True))
    b_ids = set(Reservation.objects.for_tenant(tenant_b).values_list("pk", flat=True))
    assert reservation_a.pk in a_ids
    assert reservation_a.pk not in b_ids
    assert reservation_b.pk in b_ids
    assert reservation_b.pk not in a_ids


@pytest.mark.django_db
def test_selector_rejects_cross_tenant_reservation(actor_a, reservation_b):
    from apps.sales.exceptions import ReservationNotFound
    with pytest.raises(ReservationNotFound):
        ReservationSelector.get_reservation(actor=actor_a, reservation_id=reservation_b.pk)


@pytest.mark.django_db
def test_selector_list_scoped(actor_a, reservation_a, reservation_b):
    qs = ReservationSelector.list_reservations(actor=actor_a, filters={})
    ids = set(qs.values_list("pk", flat=True))
    assert reservation_a.pk in ids
    assert reservation_b.pk not in ids


@pytest.mark.django_db
def test_for_tenant_none_returns_empty(reservation_a):
    assert Reservation.objects.for_tenant(None).count() == 0