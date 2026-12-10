import pytest


pytestmark = pytest.mark.django_db


def test_other_tenant_warehouse_not_listed(api_client_for, owner_user, warehouse, other_warehouse, tenant):
    client = api_client_for(owner_user)
    response = client.get(f"/api/t/{tenant.slug}/warehouse/warehouses/")
    body = response.json()
    ids = [str(row["id"]) for row in body["data"]]
    assert str(warehouse.pk) in ids
    assert str(other_warehouse.pk) not in ids


def test_retrieve_other_tenant_warehouse_returns_404(api_client_for, owner_user, other_warehouse, tenant):
    client = api_client_for(owner_user)
    response = client.get(f"/api/t/{tenant.slug}/warehouse/warehouses/{other_warehouse.pk}/")
    assert response.status_code == 404


def test_update_other_tenant_warehouse_returns_404(api_client_for, owner_user, other_warehouse, tenant):
    client = api_client_for(owner_user)
    response = client.patch(f"/api/t/{tenant.slug}/warehouse/warehouses/{other_warehouse.pk}/", {"name": "Hijack"}, format="json")
    assert response.status_code == 404


def test_create_location_on_other_tenant_warehouse_returns_404(api_client_for, owner_user, other_warehouse, tenant):
    client = api_client_for(owner_user)
    response = client.post(f"/api/t/{tenant.slug}/warehouse/warehouses/{other_warehouse.pk}/locations/", {"name": "Hijack"}, format="json")
    assert response.status_code == 404


def test_assign_user_to_other_tenant_warehouse_returns_404(api_client_for, owner_user, third_user, other_warehouse, tenant):
    client = api_client_for(owner_user)
    response = client.post(f"/api/t/{tenant.slug}/warehouse/warehouses/{other_warehouse.pk}/assignments/", {"user": str(third_user.pk)}, format="json")
    assert response.status_code == 404


def test_queryset_for_tenant_none_returns_empty(warehouse):
    from apps.warehouse.models import Warehouse
    assert Warehouse.objects.for_tenant(None).count() == 0


def test_queryset_for_tenant_id_none_returns_empty(warehouse):
    from apps.warehouse.models import Warehouse
    assert Warehouse.objects.for_tenant_id(None).count() == 0