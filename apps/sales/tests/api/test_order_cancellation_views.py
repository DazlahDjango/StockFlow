# apps/sales/tests/api/test_order_cancellation_views.py

import pytest


@pytest.mark.django_db
def test_create_cancellation(api_client, url, order):
    payload = {"order_id": str(order.pk), "reason": "customer_request"}
    resp = api_client.post(f"{url}/order-cancellation/", payload, format="json")
    assert resp.status_code == 201
    assert resp.data["status"] == "requested"


@pytest.mark.django_db
def test_create_cancellation_requires_reason(api_client, url, order):
    payload = {"order_id": str(order.pk)}
    resp = api_client.post(f"{url}/order-cancellation/", payload, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_approve_cancellation(api_client, url, order):
    payload = {"order_id": str(order.pk), "reason": "customer_request"}
    create_resp = api_client.post(f"{url}/order-cancellation/", payload, format="json")
    cid = create_resp.data["id"]
    resp = api_client.post(f"{url}/order-cancellation/{cid}/approve/", {}, format="json")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_reject_cancellation_requires_reason(api_client, url, order):
    payload = {"order_id": str(order.pk), "reason": "customer_request"}
    create_resp = api_client.post(f"{url}/order-cancellation/", payload, format="json")
    cid = create_resp.data["id"]
    resp = api_client.post(f"{url}/order-cancellation/{cid}/reject/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_cancellation_order_link(api_client, url, order):
    payload = {"order_id": str(order.pk), "reason": "customer_request"}
    create_resp = api_client.post(f"{url}/order-cancellation/", payload, format="json")
    cid = create_resp.data["id"]
    resp = api_client.get(f"{url}/order-cancellation/{cid}/order/")
    assert resp.status_code == 200
    assert str(resp.data["id"]) == str(order.pk)