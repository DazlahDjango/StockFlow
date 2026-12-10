# apps/catalog/tests/test_endpoints/test_category_endpoints.py

import pytest
from rest_framework import status


@pytest.mark.django_db
def test_list_categories_unauthenticated_denied(api_client, tenant_url):
    response = api_client.get(tenant_url("categories/"))
    assert response.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN)


@pytest.mark.django_db
def test_create_category(auth_client, tenant_url):
    response = auth_client.post(tenant_url("categories/"), {"name": "Electronics"}, format="json")
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["name"] == "Electronics"
    assert response.data["slug"] == "electronics"


@pytest.mark.django_db
def test_create_category_invalid_payload(auth_client, tenant_url):
    response = auth_client.post(tenant_url("categories/"), {"name": ""}, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data["error"]["code"] == "validation_error"


@pytest.mark.django_db
def test_retrieve_category(auth_client, tenant_url, category):
    response = auth_client.get(tenant_url(f"categories/{category.pk}/"))
    assert response.status_code == status.HTTP_200_OK
    assert str(response.data["id"]) == str(category.pk)


@pytest.mark.django_db
def test_update_category(auth_client, tenant_url, category):
    response = auth_client.patch(tenant_url(f"categories/{category.pk}/"), {"name": "Renamed"}, format="json")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["name"] == "Renamed"


@pytest.mark.django_db
def test_delete_category(auth_client, tenant_url):
    create = auth_client.post(tenant_url("categories/"), {"name": "Disposable"}, format="json")
    pk = create.data["id"]
    response = auth_client.delete(tenant_url(f"categories/{pk}/"))
    assert response.status_code == status.HTTP_204_NO_CONTENT


@pytest.mark.django_db
def test_archive_category(auth_client, tenant_url):
    create = auth_client.post(tenant_url("categories/"), {"name": "Archivable"}, format="json")
    pk = create.data["id"]
    response = auth_client.post(tenant_url(f"categories/{pk}/archive/"))
    assert response.status_code == status.HTTP_200_OK
    assert response.data["status"] == "archived"


@pytest.mark.django_db
def test_activate_category(auth_client, tenant_url):
    create = auth_client.post(tenant_url("categories/"), {"name": "Activatable"}, format="json")
    pk = create.data["id"]
    response = auth_client.post(tenant_url(f"categories/{pk}/activate/"))
    assert response.status_code == status.HTTP_200_OK
    assert response.data["status"] == "active"


@pytest.mark.django_db
def test_restore_category(auth_client, tenant_url):
    create = auth_client.post(tenant_url("categories/"), {"name": "Restorable"}, format="json")
    pk = create.data["id"]
    auth_client.delete(tenant_url(f"categories/{pk}/"))
    response = auth_client.post(tenant_url(f"categories/{pk}/restore/"))
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_cross_tenant_category_not_visible(auth_client, tenant_url, other_category):
    response = auth_client.get(tenant_url(f"categories/{other_category.pk}/"))
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_category_filter_by_status(auth_client, tenant_url):
    auth_client.post(tenant_url("categories/"), {"name": "Draft Cat", "status": "draft"}, format="json")
    auth_client.post(tenant_url("categories/"), {"name": "Active Cat", "status": "active"}, format="json")
    response = auth_client.get(tenant_url("categories/?status=active"))
    assert response.status_code == status.HTTP_200_OK
    results = response.data.get("results", response.data)
    assert all(item["status"] == "active" for item in results)