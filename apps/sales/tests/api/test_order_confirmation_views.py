# apps/sales/tests/api/test_order_confirmation_views.py

import pytest


@pytest.mark.django_db
def test_confirm_route(api_client, url, order_with_lines):
    resp = api_client.post(f"{url}/order-confirmation/{order_with_lines.pk}/confirm/", {"skip_availability": True}, format="json")
    assert resp.status_code == 200
    assert resp.data["status"] == "confirmed"


@pytest.mark.django_db
def test_readiness_route(api_client, url, order_with_lines):
    resp = api_client.get(f"{url}/order-confirmation/{order_with_lines.pk}/readiness/")
    assert resp.status_code == 200
    assert resp.data["ready"] is True


@pytest.mark.django_db
def test_auto_confirm_route(api_client, url, order_with_lines):
    resp = api_client.post(f"{url}/order-confirmation/{order_with_lines.pk}/auto-confirm/", {}, format="json")
    assert resp.status_code in (200, 409)