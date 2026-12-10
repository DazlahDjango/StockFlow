import pytest


pytestmark = pytest.mark.django_db


def test_list_warehouses_empty(api_client_for, owner_user, warehouse_url):
    client = api_client_for(owner_user)
    response = client.get(warehouse_url)
    assert response.status_code == 200
    body = response.json()
    assert body["meta"]["count"] == 0
    assert body["data"] == []


def test_create_warehouse(api_client_for, owner_user, warehouse_url):
    client = api_client_for(owner_user)
    response = client.post(warehouse_url, {"name": "New Warehouse", "code": "WH-NEW"}, format="json")
    assert response.status_code == 201
    body = response.json()["data"]
    assert body["code"] == "WH-NEW"
    assert body["name"] == "New Warehouse"
    assert body["status"] == "draft"


def test_create_warehouse_auto_code(api_client_for, owner_user, warehouse_url):
    client = api_client_for(owner_user)
    response = client.post(warehouse_url, {"name": "Auto Warehouse"}, format="json")
    assert response.status_code == 201
    assert response.json()["data"]["code"].startswith("WH-")


def test_retrieve_warehouse(api_client_for, owner_user, warehouse, warehouse_url):
    client = api_client_for(owner_user)
    response = client.get(f"{warehouse_url}{warehouse.pk}/")
    assert response.status_code == 200
    assert str(response.json()["data"]["id"]) == str(warehouse.pk)


def test_update_warehouse(api_client_for, owner_user, warehouse, warehouse_url):
    client = api_client_for(owner_user)
    response = client.patch(f"{warehouse_url}{warehouse.pk}/", {"name": "Renamed"}, format="json")
    assert response.status_code == 200
    assert response.json()["data"]["name"] == "Renamed"


def test_activate_warehouse(api_client_for, owner_user, warehouse, warehouse_url):
    from apps.warehouse.constants import WarehouseStatus
    warehouse.status = WarehouseStatus.DRAFT
    warehouse.save(update_fields=["status"])
    client = api_client_for(owner_user)
    response = client.post(f"{warehouse_url}{warehouse.pk}/activate/")
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "active"


def test_activate_active_warehouse_returns_409(api_client_for, owner_user, warehouse, warehouse_url):
    client = api_client_for(owner_user)
    response = client.post(f"{warehouse_url}{warehouse.pk}/activate/")
    assert response.status_code == 409


def test_suspend_warehouse(api_client_for, owner_user, warehouse, warehouse_url):
    client = api_client_for(owner_user)
    response = client.post(f"{warehouse_url}{warehouse.pk}/suspend/")
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "suspended"


def test_archive_warehouse(api_client_for, owner_user, warehouse, warehouse_url):
    client = api_client_for(owner_user)
    response = client.post(f"{warehouse_url}{warehouse.pk}/archive/", {"reason": "close"}, format="json")
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "archived"


def test_set_default_warehouse(api_client_for, owner_user, warehouse, warehouse_url):
    client = api_client_for(owner_user)
    response = client.post(f"{warehouse_url}{warehouse.pk}/set-default/")
    assert response.status_code == 200
    assert response.json()["data"]["is_default"] is True


def test_delete_warehouse_with_active_locations_returns_400(api_client_for, owner_user, warehouse, location, warehouse_url):
    client = api_client_for(owner_user)
    response = client.delete(f"{warehouse_url}{warehouse.pk}/")
    assert response.status_code == 400


def test_delete_empty_warehouse(api_client_for, owner_user, warehouse, warehouse_url):
    client = api_client_for(owner_user)
    response = client.delete(f"{warehouse_url}{warehouse.pk}/")
    assert response.status_code == 204


def test_create_warehouse_missing_name_returns_400(api_client_for, owner_user, warehouse_url):
    client = api_client_for(owner_user)
    response = client.post(warehouse_url, {}, format="json")
    assert response.status_code == 400
    assert "name" in response.json()["error"]["details"]