# apps/sales/tests/api/test_reservation_views.py

import pytest


@pytest.mark.django_db
def test_list_reservations(api_client, url, reservation):
    resp = api_client.get(f"{url}/reservations/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_retrieve_reservation(api_client, url, reservation):
    resp = api_client.get(f"{url}/reservations/{reservation.pk}/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_create_reservation_requires_order(api_client, url):
    resp = api_client.post(f"{url}/reservations/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_release_reservation(api_client, url, reservation):
    resp = api_client.post(f"{url}/reservations/{reservation.pk}/release/", {"reason": "manual_release"}, format="json")
    assert resp.status_code in (200, 409)


@pytest.mark.django_db
def test_reserve_order_route(api_client, url, order_with_lines):
    resp = api_client.post(f"{url}/reservations/reserve-order/", {"order_id": str(order_with_lines.pk)}, format="json")
    assert resp.status_code in (200, 409)


@pytest.mark.django_db
def test_expiring_route(api_client, url):
    resp = api_client.get(f"{url}/reservations/expiring/")
    assert resp.status_code == 200