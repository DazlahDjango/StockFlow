# apps/catalog/tests/test_endpoints/test_500_guards.py

import pytest
from rest_framework import status


@pytest.mark.django_db
def test_create_category_with_invalid_uuid_parent(auth_client, tenant_url):
    response = auth_client.post(tenant_url("categories/"), {"name": "X", "parent": "not-a-uuid"}, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_create_product_with_invalid_uuid_category(auth_client, tenant_url):
    response = auth_client.post(tenant_url("products/"), {"name": "X", "sku": "X-1", "category": "not-a-uuid"}, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_create_product_with_nonexistent_category(auth_client, tenant_url):
    response = auth_client.post(
        tenant_url("products/"),
        {"name": "X", "sku": "X-2", "category": "00000000-0000-0000-0000-000000000000"},
        format="json",
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_create_attribute_value_with_both_targets(auth_client, tenant_url, attribute, product, variant):
    response = auth_client.post(
        tenant_url("product-attribute-values/"),
        {"attribute": str(attribute.pk), "product": str(product.pk), "variant": str(variant.pk), "value_text": "x"},
        format="json",
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_create_image_negative_file_size(auth_client, tenant_url, product):
    response = auth_client.post(
        tenant_url("product-images/"),
        {"product": str(product.pk), "url": "https://cdn.test.local/a.png", "file_size": -1},
        format="json",
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST