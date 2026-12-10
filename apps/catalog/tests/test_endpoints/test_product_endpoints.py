# apps/catalog/tests/test_endpoints/test_product_endpoints.py

import pytest
from rest_framework import status


@pytest.mark.django_db
def test_create_product(auth_client, tenant_url):
    response = auth_client.post(tenant_url("products/"), {"name": "Widget", "sku": "WIDGET-API-1"}, format="json")
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["sku"] == "WIDGET-API-1"


@pytest.mark.django_db
def test_create_product_duplicate_sku(auth_client, tenant_url, product):
    response = auth_client.post(tenant_url("products/"), {"name": "Dup", "sku": product.sku}, format="json")
    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.data["error"]["code"] == "catalog_sku_already_exists"


@pytest.mark.django_db
def test_retrieve_product(auth_client, tenant_url, product):
    response = auth_client.get(tenant_url(f"products/{product.pk}/"))
    assert response.status_code == status.HTTP_200_OK
    assert response.data["sku"] == product.sku


@pytest.mark.django_db
def test_update_product(auth_client, tenant_url, product):
    response = auth_client.patch(tenant_url(f"products/{product.pk}/"), {"name": "Renamed"}, format="json")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["name"] == "Renamed"


@pytest.mark.django_db
def test_publish_product(auth_client, tenant_url, product):
    response = auth_client.post(tenant_url(f"products/{product.pk}/publish/"))
    assert response.status_code == status.HTTP_200_OK
    assert response.data["status"] == "active"


@pytest.mark.django_db
def test_discontinue_product(auth_client, tenant_url, product):
    response = auth_client.post(tenant_url(f"products/{product.pk}/discontinue/"))
    assert response.status_code == status.HTTP_200_OK
    assert response.data["lifecycle_stage"] == "discontinued"


@pytest.mark.django_db
def test_archive_product(auth_client, tenant_url, product):
    response = auth_client.post(tenant_url(f"products/{product.pk}/archive/"))
    assert response.status_code == status.HTTP_200_OK
    assert response.data["status"] == "archived"


@pytest.mark.django_db
def test_delete_product_with_variants_fails(auth_client, tenant_url, product, variant):
    response = auth_client.delete(tenant_url(f"products/{product.pk}/"))
    assert response.status_code == status.HTTP_409_CONFLICT


@pytest.mark.django_db
def test_delete_product(auth_client, tenant_url):
    create = auth_client.post(tenant_url("products/"), {"name": "Disposable", "sku": "DISP-API-1"}, format="json")
    pk = create.data["id"]
    response = auth_client.delete(tenant_url(f"products/{pk}/"))
    assert response.status_code == status.HTTP_204_NO_CONTENT


@pytest.mark.django_db
def test_restore_product(auth_client, tenant_url):
    create = auth_client.post(tenant_url("products/"), {"name": "Restorable", "sku": "RST-API-1"}, format="json")
    pk = create.data["id"]
    auth_client.delete(tenant_url(f"products/{pk}/"))
    response = auth_client.post(tenant_url(f"products/{pk}/restore/"))
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_product_filter_by_sku(auth_client, tenant_url, product):
    response = auth_client.get(tenant_url(f"products/?sku={product.sku}"))
    assert response.status_code == status.HTTP_200_OK
    results = response.data.get("results", response.data)
    assert any(item["sku"] == product.sku for item in results)


@pytest.mark.django_db
def test_product_search(auth_client, tenant_url, product):
    response = auth_client.get(tenant_url(f"products/?search={product.name[:4]}"))
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_product_variants_subresource(auth_client, tenant_url, product, variant):
    response = auth_client.get(tenant_url(f"products/{product.pk}/variants/"))
    assert response.status_code == status.HTTP_200_OK
    results = response.data.get("results", response.data)
    assert any(str(item["id"]) == str(variant.pk) for item in results)


@pytest.mark.django_db
def test_cross_tenant_product_not_visible(auth_client, tenant_url, other_product):
    response = auth_client.get(tenant_url(f"products/{other_product.pk}/"))
    assert response.status_code == status.HTTP_404_NOT_FOUND