# apps/sales/tests/api/test_sales_order_views.py

import pytest


@pytest.mark.django_db
def test_list_orders_returns_scoped_page(api_client, url, order):
    resp = api_client.get(f"{url}/orders/")
    assert resp.status_code == 200
    assert resp.data["count"] >= 1


@pytest.mark.django_db
def test_list_orders_with_filter(api_client, url, order):
    resp = api_client.get(f"{url}/orders/?status=draft")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_retrieve_order(api_client, url, order):
    resp = api_client.get(f"{url}/orders/{order.pk}/")
    assert resp.status_code == 200
    assert str(resp.data["id"]) == str(order.pk)


@pytest.mark.django_db
def test_create_order(api_client, url):
    payload = {
        "currency": "USD",
        "lines": [{"sku": "API-CREATE-1", "quantity": "1", "unit_price": "25.00"}],
    }
    resp = api_client.post(f"{url}/orders/", payload, format="json")
    assert resp.status_code == 201
    assert resp.data["order_number"]


@pytest.mark.django_db
def test_create_order_invalid_lines(api_client, url):
    resp = api_client.post(f"{url}/orders/", {"currency": "USD", "lines": []}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_update_order(api_client, url, order):
    resp = api_client.patch(f"{url}/orders/{order.pk}/", {"notes": "updated"}, format="json")
    assert resp.status_code == 200
    assert resp.data["notes"] == "updated"


@pytest.mark.django_db
def test_destroy_order_cancels(api_client, url, order):
    resp = api_client.delete(f"{url}/orders/{order.pk}/", {"reason": "customer_request"}, format="json")
    assert resp.status_code in (204, 200)
    order.refresh_from_db()
    assert order.status == "cancelled"


@pytest.mark.django_db
def test_confirm_action(api_client, url, order_with_lines):
    resp = api_client.post(f"{url}/orders/{order_with_lines.pk}/confirm/", {"skip_availability": True}, format="json")
    assert resp.status_code == 200
    assert resp.data["status"] == "confirmed"


@pytest.mark.django_db
def test_hold_action(api_client, url, order):
    resp = api_client.post(f"{url}/orders/{order.pk}/hold/", {"reason": "checking"}, format="json")
    assert resp.status_code == 200
    assert resp.data["status"] == "on_hold"


@pytest.mark.django_db
def test_release_action(api_client, url, order):
    order.status = "on_hold"
    order.save(update_fields=["status"])
    resp = api_client.post(f"{url}/orders/{order.pk}/release/", {}, format="json")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_cancel_action(api_client, url, order):
    resp = api_client.post(f"{url}/orders/{order.pk}/cancel/", {"reason": "customer_request"}, format="json")
    assert resp.status_code == 200
    assert resp.data["status"] == "cancelled"


@pytest.mark.django_db
def test_pending_availability(api_client, url, order_with_lines):
    resp = api_client.get(f"{url}/orders/{order_with_lines.pk}/pending-availability/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_allowed_transitions(api_client, url, order):
    resp = api_client.get(f"{url}/orders/{order.pk}/allowed-transitions/")
    assert resp.status_code == 200
    assert "transitions" in resp.data


@pytest.mark.django_db
def test_export_orders(api_client, url, order):
    resp = api_client.get(f"{url}/orders/export/")
    assert resp.status_code == 200
    assert "rows" in resp.data


@pytest.mark.django_db
def test_retrieve_nonexistent_returns_404(api_client, url):
    import uuid
    resp = api_client.get(f"{url}/orders/{uuid.uuid4()}/")
    assert resp.status_code == 404