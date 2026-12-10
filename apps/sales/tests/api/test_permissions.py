# apps/sales/tests/api/test_permissions.py

import pytest


@pytest.mark.django_db
def test_view_only_actor_can_list_orders(scoped_client, patch_sales_actor, scoped_actor, url, order):
    patch_sales_actor(scoped_actor)
    resp = scoped_client.get(f"{url}/orders/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_view_only_actor_cannot_create_order(scoped_client, patch_sales_actor, scoped_actor, url):
    patch_sales_actor(scoped_actor)
    payload = {"currency": "USD", "lines": [{"sku": "X", "quantity": "1", "unit_price": "1"}]}
    resp = scoped_client.post(f"{url}/orders/", payload, format="json")
    assert resp.status_code == 403


@pytest.mark.django_db
def test_view_only_actor_cannot_approve_order(scoped_client, patch_sales_actor, scoped_actor, url, order_with_lines):
    patch_sales_actor(scoped_actor)
    api_client = scoped_client
    resp = api_client.post(f"{url}/order-approval/{order_with_lines.pk}/approve/", {}, format="json")
    assert resp.status_code == 403


@pytest.mark.django_db
def test_view_only_actor_cannot_blacklist_customer(scoped_client, patch_sales_actor, scoped_actor, url, customer):
    patch_sales_actor(scoped_actor)
    resp = scoped_client.post(f"{url}/customers/{customer.pk}/blacklist/", {"reason": "x"}, format="json")
    assert resp.status_code == 403


@pytest.mark.django_db
def test_view_only_actor_cannot_edit_policy(scoped_client, patch_sales_actor, scoped_actor, url, sales_policy):
    patch_sales_actor(scoped_actor)
    resp = scoped_client.patch(f"{url}/policies/{sales_policy.pk}/", {"value": {"value": True}}, format="json")
    assert resp.status_code == 403


@pytest.mark.django_db
def test_view_only_actor_cannot_create_note(scoped_client, patch_sales_actor, scoped_actor, url, order):
    patch_sales_actor(scoped_actor)
    resp = scoped_client.post(f"{url}/notes/", {"order_id": str(order.pk), "body": "x"}, format="json")
    assert resp.status_code == 403


@pytest.mark.django_db
def test_unauthenticated_returns_401(url, order):
    from rest_framework.test import APIClient
    client = APIClient()
    resp = client.get(f"{url}/orders/")
    assert resp.status_code in (401, 403)