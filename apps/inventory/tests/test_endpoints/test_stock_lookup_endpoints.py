import pytest
from decimal import Decimal
from rest_framework import status
from apps.inventory.tests.factories import StockBalanceFactory, StockMovementFactory

@pytest.mark.django_db
def test_stock_lookup_success(auth_client, tenant_url, tenant, product, warehouse):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"), quantity_reserved=Decimal("2.00"))
    
    response = auth_client.get(f"{tenant_url}lookup/?product={product.pk}&warehouse={warehouse.pk}")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["on_hand"] == "10.0000"
    assert response.data["data"]["available"] == "8.0000"

@pytest.mark.django_db
def test_stock_lookup_missing_product(auth_client, tenant_url):
    response = auth_client.get(f"{tenant_url}lookup/")
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data["error"]["code"] == "invalid_request"

@pytest.mark.django_db
def test_movement_history(auth_client, tenant_url, tenant, product, warehouse):
    StockMovementFactory(tenant=tenant, product=product, warehouse=warehouse, direction="in", quantity=Decimal("5.00"))
    StockMovementFactory(tenant=tenant, product=product, warehouse=warehouse, direction="in", quantity=Decimal("5.00"))
    
    response = auth_client.get(f"{tenant_url}history/?product={product.pk}&warehouse={warehouse.pk}")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["data"]) == 2

@pytest.mark.django_db
def test_movement_history_missing_product(auth_client, tenant_url):
    response = auth_client.get(f"{tenant_url}history/")
    assert response.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.django_db
def test_balance_explanation(auth_client, tenant_url, tenant, product, warehouse):
    StockMovementFactory(tenant=tenant, product=product, warehouse=warehouse, direction="in", quantity=Decimal("10.00"))
    
    response = auth_client.get(f"{tenant_url}explanation/?product={product.pk}&warehouse={warehouse.pk}")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["final_balance"] == "10.0000"
    assert len(response.data["data"]["steps"]) == 1

@pytest.mark.django_db
def test_balance_explanation_missing_params(auth_client, tenant_url, product):
    # Missing warehouse
    response = auth_client.get(f"{tenant_url}explanation/?product={product.pk}")
    assert response.status_code == status.HTTP_400_BAD_REQUEST