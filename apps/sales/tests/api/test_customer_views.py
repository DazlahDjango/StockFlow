# apps/sales/tests/api/test_customer_views.py

import pytest


@pytest.mark.django_db
def test_list_customers(api_client, url, customer):
    resp = api_client.get(f"{url}/customers/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_retrieve_customer(api_client, url, customer):
    resp = api_client.get(f"{url}/customers/{customer.pk}/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_create_customer(api_client, url):
    resp = api_client.post(f"{url}/customers/", {"name": "New Customer", "email": "new@test.local"}, format="json")
    assert resp.status_code == 201
    assert resp.data["name"] == "New Customer"


@pytest.mark.django_db
def test_create_customer_invalid(api_client, url):
    resp = api_client.post(f"{url}/customers/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_update_customer(api_client, url, customer):
    resp = api_client.patch(f"{url}/customers/{customer.pk}/", {"name": "Renamed"}, format="json")
    assert resp.status_code == 200
    assert resp.data["name"] == "Renamed"


@pytest.mark.django_db
def test_delete_customer(api_client, url, customer):
    resp = api_client.delete(f"{url}/customers/{customer.pk}/")
    assert resp.status_code == 204


@pytest.mark.django_db
def test_blacklist_customer(api_client, url, customer):
    resp = api_client.post(f"{url}/customers/{customer.pk}/blacklist/", {"reason": "fraud"}, format="json")
    assert resp.status_code == 200
    assert resp.data["status"] == "blacklisted"


@pytest.mark.django_db
def test_blacklist_requires_reason(api_client, url, customer):
    resp = api_client.post(f"{url}/customers/{customer.pk}/blacklist/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_unblacklist(api_client, url, customer):
    api_client.post(f"{url}/customers/{customer.pk}/blacklist/", {"reason": "fraud"}, format="json")
    resp = api_client.post(f"{url}/customers/{customer.pk}/unblacklist/", {}, format="json")
    assert resp.status_code == 200
    assert resp.data["status"] == "suspended"


@pytest.mark.django_db
def test_change_status(api_client, url, customer):
    resp = api_client.post(f"{url}/customers/{customer.pk}/status/", {"status": "suspended", "reason": "hold"}, format="json")
    assert resp.status_code == 200
    assert resp.data["status"] == "suspended"


@pytest.mark.django_db
def test_export_customers(api_client, url, customer):
    resp = api_client.get(f"{url}/customers/export/")
    assert resp.status_code == 200
    assert "rows" in resp.data