import pytest


pytestmark = pytest.mark.django_db


def test_middleware_resolves_warehouse_from_url(api_client_for, owner_user, warehouse, tenant):
    client = api_client_for(owner_user)
    response = client.get(f"/api/t/{tenant.slug}/warehouse/warehouses/{warehouse.pk}/locations/")
    assert response.status_code == 200


def test_middleware_skips_exempt_paths(api_client_for, owner_user):
    client = api_client_for(owner_user)
    response = client.get("/api/schema/")
    assert response.status_code in (200, 401, 403)


def test_middleware_returns_404_for_nonexistent_warehouse(api_client_for, owner_user, tenant):
    client = api_client_for(owner_user)
    response = client.get(f"/api/t/{tenant.slug}/warehouse/warehouses/00000000-0000-0000-0000-000000000000/locations/")
    assert response.status_code in (403, 404)