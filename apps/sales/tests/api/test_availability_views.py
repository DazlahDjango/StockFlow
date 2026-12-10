# apps/sales/tests/api/test_availability_views.py

import pytest


@pytest.mark.django_db
def test_product_availability(api_client, url, product):
    resp = api_client.get(f"{url}/availability/product/{product.pk}/")
    assert resp.status_code == 200
    assert "available_quantity" in resp.data


@pytest.mark.django_db
def test_warehouse_availability(api_client, url, warehouse):
    resp = api_client.get(f"{url}/availability/warehouse/{warehouse.pk}/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_bulk_requires_ids(api_client, url):
    resp = api_client.post(f"{url}/availability/bulk/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_bulk_availability(api_client, url, product):
    payload = {"product_ids": [product.pk]}
    resp = api_client.post(f"{url}/availability/bulk/", payload, format="json")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_check_requires_payload(api_client, url):
    resp = api_client.post(f"{url}/availability/check/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_check_availability(api_client, url, product):
    payload = {"product_id": product.pk, "quantity": "1"}
    resp = api_client.post(f"{url}/availability/check/", payload, format="json")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_inventory_snapshot(api_client, url):
    import uuid
    resp = api_client.get(f"{url}/availability/inventory-snapshot/{uuid.uuid4()}/")
    assert resp.status_code in (200, 502)