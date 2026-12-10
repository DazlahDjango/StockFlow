import pytest


pytestmark = pytest.mark.django_db


def test_missing_tenant_slug_returns_404(api_client_for, owner_user):
    client = api_client_for(owner_user)
    response = client.get("/api/t/nonexistent-tenant/warehouse/warehouses/")
    assert response.status_code in (403, 404)


def test_missing_auth_returns_401():
    from rest_framework.test import APIClient
    client = APIClient()
    response = client.get("/api/t/any/warehouse/warehouses/")
    assert response.status_code in (401, 403, 404)


def test_list_warehouses_returns_200(api_client_for, owner_user, warehouse, warehouse_url):
    client = api_client_for(owner_user)
    response = client.get(warehouse_url)
    assert response.status_code == 200
    assert "data" in response.json()


def test_retrieve_nonexistent_warehouse_returns_404(api_client_for, owner_user, warehouse_url):
    client = api_client_for(owner_user)
    response = client.get(f"{warehouse_url}00000000-0000-0000-0000-000000000000/")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "warehouse_not_found"


def test_invalid_payload_returns_400(api_client_for, owner_user, warehouse_url):
    client = api_client_for(owner_user)
    response = client.post(warehouse_url, {}, format="json")
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "validation_error"


def test_unknown_action_returns_404(api_client_for, owner_user, warehouse_url):
    client = api_client_for(owner_user)
    response = client.post(f"{warehouse_url}not-a-uuid/activate/")
    assert response.status_code in (404, 400)