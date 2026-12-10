# apps/catalog/tests/test_endpoints/test_unit_of_measure_endpoints.py

import pytest
from rest_framework import status


@pytest.mark.django_db
def test_create_uom(auth_client, tenant_url):
    response = auth_client.post(tenant_url("units-of-measure/"), {"name": "Kilogram", "code": "KG"}, format="json")
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["code"] == "KG"


@pytest.mark.django_db
def test_create_uom_duplicate_code(auth_client, tenant_url, unit_of_measure):
    response = auth_client.post(tenant_url("units-of-measure/"), {"name": "Dup", "code": unit_of_measure.code}, format="json")
    assert response.status_code == status.HTTP_409_CONFLICT


@pytest.mark.django_db
def test_retrieve_uom(auth_client, tenant_url, unit_of_measure):
    response = auth_client.get(tenant_url(f"units-of-measure/{unit_of_measure.pk}/"))
    assert response.status_code == status.HTTP_200_OK
    assert response.data["code"] == unit_of_measure.code


@pytest.mark.django_db
def test_update_uom(auth_client, tenant_url, unit_of_measure):
    response = auth_client.patch(tenant_url(f"units-of-measure/{unit_of_measure.pk}/"), {"name": "Pieces"}, format="json")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["name"] == "Pieces"


@pytest.mark.django_db
def test_delete_uom(auth_client, tenant_url):
    create = auth_client.post(tenant_url("units-of-measure/"), {"name": "Temp", "code": "TMP"}, format="json")
    pk = create.data["id"]
    response = auth_client.delete(tenant_url(f"units-of-measure/{pk}/"))
    assert response.status_code == status.HTTP_204_NO_CONTENT


@pytest.mark.django_db
def test_delete_uom_in_use(auth_client, tenant_url, unit_of_measure, product):
    response = auth_client.delete(tenant_url(f"units-of-measure/{unit_of_measure.pk}/"))
    assert response.status_code == status.HTTP_409_CONFLICT


@pytest.mark.django_db
def test_activate_uom(auth_client, tenant_url):
    create = auth_client.post(tenant_url("units-of-measure/"), {"name": "Box", "code": "BOX"}, format="json")
    pk = create.data["id"]
    response = auth_client.post(tenant_url(f"units-of-measure/{pk}/activate/"))
    assert response.status_code == status.HTTP_200_OK