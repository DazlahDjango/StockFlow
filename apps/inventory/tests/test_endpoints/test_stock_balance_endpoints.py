import pytest
from decimal import Decimal
from rest_framework import status
from apps.inventory.tests.factories import StockBalanceFactory

@pytest.mark.django_db
def test_list_balances(auth_client, tenant_url, tenant, product, warehouse):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse)
    response = auth_client.get(f"{tenant_url}balances/")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["results"]) >= 1

@pytest.mark.django_db
def test_availability_action(auth_client, tenant_url, tenant, product, warehouse):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"), quantity_reserved=Decimal("2.00"))
    response = auth_client.get(f"{tenant_url}balances/availability/?product={product.pk}&warehouse={warehouse.pk}")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["available"] == "8.0000"