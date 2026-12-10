# apps/catalog/tests/test_endpoints/test_product_variant_endpoints.py

import pytest
from rest_framework import status


@pytest.mark.django_db
def test_create_variant(auth_client, tenant_url, product):
    response = auth_client.post(
        tenant_url("product-variants/"),
        {"product": str(product.pk), "name": "Small", "sku": "VSMALL-API-1"},
        format="json",
    )
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["sku"] == "VSMALL-API-1"


@pytest.mark.django_db
def test_create_variant_missing_product(auth_client, tenant_url):
    response = auth_client.post(tenant_url("product-variants/"), {"name": "X", "sku": "VX-1"}, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_create_variant_duplicate_sku(auth_client, tenant_url, product, variant):
    response = auth_client.post(
        tenant_url("product-variants/"),
        {"product": str(product.pk), "name": "Dup", "sku": variant.sku},
        format="json",
    )
    assert response.status_code == status.HTTP_409_CONFLICT


@pytest.mark.django_db
def test_retrieve_variant(auth_client, tenant_url, variant):
    response = auth_client.get(tenant_url(f"product-variants/{variant.pk}/"))
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_update_variant(auth_client, tenant_url, variant):
    response = auth_client.patch(tenant_url(f"product-variants/{variant.pk}/"), {"name": "Large"}, format="json")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["name"] == "Large"


@pytest.mark.django_db
def test_activate_variant(auth_client, tenant_url, variant):
    response = auth_client.post(tenant_url(f"product-variants/{variant.pk}/activate/"))
    assert response.status_code == status.HTTP_200_OK
    assert response.data["status"] == "active"


@pytest.mark.django_db
def test_archive_variant(auth_client, tenant_url, variant):
    response = auth_client.post(tenant_url(f"product-variants/{variant.pk}/archive/"))
    assert response.status_code == status.HTTP_200_OK
    assert response.data["status"] == "discontinued"


@pytest.mark.django_db
def test_delete_variant(auth_client, tenant_url, variant):
    response = auth_client.delete(tenant_url(f"product-variants/{variant.pk}/"))
    assert response.status_code == status.HTTP_204_NO_CONTENT


@pytest.mark.django_db
def test_restore_variant(auth_client, tenant_url, variant):
    auth_client.delete(tenant_url(f"product-variants/{variant.pk}/"))
    response = auth_client.post(tenant_url(f"product-variants/{variant.pk}/restore/"))
    assert response.status_code == status.HTTP_200_OK