# apps/catalog/tests/test_endpoints/test_product_image_endpoints.py

import pytest
from rest_framework import status


@pytest.mark.django_db
def test_create_image(auth_client, tenant_url, product):
    response = auth_client.post(
        tenant_url("product-images/"),
        {"product": str(product.pk), "url": "https://cdn.test.local/api-1.png"},
        format="json",
    )
    assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.django_db
def test_create_image_missing_product(auth_client, tenant_url):
    response = auth_client.post(tenant_url("product-images/"), {"url": "https://cdn.test.local/x.png"}, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_create_image_invalid_url(auth_client, tenant_url, product):
    response = auth_client.post(
        tenant_url("product-images/"),
        {"product": str(product.pk), "url": "not-a-url"},
        format="json",
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_retrieve_image(auth_client, tenant_url, image):
    response = auth_client.get(tenant_url(f"product-images/{image.pk}/"))
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_update_image(auth_client, tenant_url, image):
    response = auth_client.patch(tenant_url(f"product-images/{image.pk}/"), {"alt_text": "Main photo"}, format="json")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["alt_text"] == "Main photo"


@pytest.mark.django_db
def test_set_primary_image(auth_client, tenant_url, image):
    response = auth_client.post(tenant_url(f"product-images/{image.pk}/set-primary/"))
    assert response.status_code == status.HTTP_200_OK
    assert response.data["is_primary"] is True


@pytest.mark.django_db
def test_delete_image(auth_client, tenant_url, image):
    response = auth_client.delete(tenant_url(f"product-images/{image.pk}/"))
    assert response.status_code == status.HTTP_204_NO_CONTENT