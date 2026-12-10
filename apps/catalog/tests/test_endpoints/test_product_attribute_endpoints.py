# apps/catalog/tests/test_endpoints/test_product_attribute_endpoints.py

import pytest
from rest_framework import status


@pytest.mark.django_db
def test_create_attribute(auth_client, tenant_url):
    response = auth_client.post(tenant_url("product-attributes/"), {"name": "Size", "code": "size", "value_type": "text"}, format="json")
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["code"] == "size"


@pytest.mark.django_db
def test_create_attribute_duplicate_code(auth_client, tenant_url, attribute):
    response = auth_client.post(tenant_url("product-attributes/"), {"name": "Dup", "code": attribute.code, "value_type": "text"}, format="json")
    assert response.status_code == status.HTTP_409_CONFLICT


@pytest.mark.django_db
def test_retrieve_attribute(auth_client, tenant_url, attribute):
    response = auth_client.get(tenant_url(f"product-attributes/{attribute.pk}/"))
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_update_attribute(auth_client, tenant_url, attribute):
    response = auth_client.patch(tenant_url(f"product-attributes/{attribute.pk}/"), {"name": "Colour"}, format="json")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["name"] == "Colour"


@pytest.mark.django_db
def test_delete_attribute(auth_client, tenant_url):
    create = auth_client.post(tenant_url("product-attributes/"), {"name": "Temp", "code": "temp", "value_type": "text"}, format="json")
    pk = create.data["id"]
    response = auth_client.delete(tenant_url(f"product-attributes/{pk}/"))
    assert response.status_code == status.HTTP_204_NO_CONTENT


@pytest.mark.django_db
def test_create_attribute_value(auth_client, tenant_url, attribute, product):
    response = auth_client.post(
        tenant_url("product-attribute-values/"),
        {"attribute": str(attribute.pk), "product": str(product.pk), "value_text": "red"},
        format="json",
    )
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["value_text"] == "red"


@pytest.mark.django_db
def test_create_attribute_value_neither_product_nor_variant(auth_client, tenant_url, attribute):
    response = auth_client.post(tenant_url("product-attribute-values/"), {"attribute": str(attribute.pk), "value_text": "x"}, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_create_attribute_value_both_product_and_variant(auth_client, tenant_url, attribute, product, variant):
    response = auth_client.post(
        tenant_url("product-attribute-values/"),
        {"attribute": str(attribute.pk), "product": str(product.pk), "variant": str(variant.pk), "value_text": "x"},
        format="json",
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_attribute_values_subresource(auth_client, tenant_url, attribute, attribute_value):
    response = auth_client.get(tenant_url(f"product-attributes/{attribute.pk}/values/"))
    assert response.status_code == status.HTTP_200_OK
    results = response.data.get("results", response.data)
    assert any(str(item["id"]) == str(attribute_value.pk) for item in results)