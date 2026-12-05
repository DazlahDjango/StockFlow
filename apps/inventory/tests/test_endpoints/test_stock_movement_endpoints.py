import pytest
from rest_framework import status
from apps.inventory.tests.factories import StockMovementFactory

@pytest.mark.django_db
def test_list_movements(auth_client, tenant_url, tenant):
    StockMovementFactory(tenant=tenant)
    response = auth_client.get(f"{tenant_url}movements/")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["results"]) >= 1

@pytest.mark.django_db
def test_retrieve_movement(auth_client, tenant_url, tenant):
    movement = StockMovementFactory(tenant=tenant)
    response = auth_client.get(f"{tenant_url}movements/{movement.pk}/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["id"] == movement.pk