import pytest
from decimal import Decimal
from rest_framework import status
from apps.inventory.constants import TransferStatus
from apps.inventory.tests.factories import StockBalanceFactory, StockTransferFactory, StockTransferLineFactory

@pytest.mark.django_db
def test_list_transfers(auth_client, tenant_url, tenant, warehouse, warehouse_b):
    transfer = StockTransferFactory(tenant=tenant, source_warehouse=warehouse, destination_warehouse=warehouse_b)

    response = auth_client.get(f"{tenant_url}transfers/")

    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"][0]["id"] == transfer.pk
    assert response.data["meta"]["total_count"] == 1

@pytest.mark.django_db
def test_create_transfer(auth_client, tenant_url, tenant, warehouse, warehouse_b, product):
    data = {
        "source_warehouse": str(warehouse.pk),
        "destination_warehouse": str(warehouse_b.pk),
        "lines": [{"product": str(product.pk), "quantity": "5.00"}],
        "note": "Restock"
    }
    response = auth_client.post(f"{tenant_url}transfers/", data, HTTP_IDEMPOTENCY_KEY="inventory-idem-test-create-tx")
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["data"]["status"] == TransferStatus.DRAFT

@pytest.mark.django_db
def test_create_transfer_missing_idempotency(auth_client, tenant_url, tenant, warehouse, warehouse_b, product):
    data = {
        "source_warehouse": str(warehouse.pk),
        "destination_warehouse": str(warehouse_b.pk),
        "lines": [{"product": str(product.pk), "quantity": "5.00"}]
    }
    response = auth_client.post(f"{tenant_url}transfers/", data)
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.data["error"]["code"] == "idempotency_key_required"

@pytest.mark.django_db
def test_approve_transfer(auth_client, tenant_url, tenant, warehouse, warehouse_b):
    transfer = StockTransferFactory(tenant=tenant, source_warehouse=warehouse, destination_warehouse=warehouse_b, status=TransferStatus.DRAFT)
    response = auth_client.post(f"{tenant_url}transfers/{transfer.pk}/approve/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["status"] == TransferStatus.APPROVED

@pytest.mark.django_db
def test_complete_transfer(auth_client, tenant_url, tenant, product, warehouse, warehouse_b):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"))
    transfer = StockTransferFactory(tenant=tenant, source_warehouse=warehouse, destination_warehouse=warehouse_b, status=TransferStatus.APPROVED)
    StockTransferLineFactory(tenant=tenant, transfer=transfer, product=product, quantity=Decimal("5.00"))
    
    response = auth_client.post(f"{tenant_url}transfers/{transfer.pk}/complete/", HTTP_IDEMPOTENCY_KEY="inventory-idem-test-complete-tx")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["status"] == TransferStatus.COMPLETED

@pytest.mark.django_db
def test_complete_transfer_insufficient_stock(auth_client, tenant_url, tenant, product, warehouse, warehouse_b):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("2.00"))
    transfer = StockTransferFactory(tenant=tenant, source_warehouse=warehouse, destination_warehouse=warehouse_b, status=TransferStatus.APPROVED)
    StockTransferLineFactory(tenant=tenant, transfer=transfer, product=product, quantity=Decimal("5.00"))
    
    response = auth_client.post(f"{tenant_url}transfers/{transfer.pk}/complete/", HTTP_IDEMPOTENCY_KEY="inventory-idem-test-complete-tx-fail")
    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.data["error"]["code"] == "insufficient_stock"

@pytest.mark.django_db
def test_cancel_transfer(auth_client, tenant_url, tenant, warehouse, warehouse_b):
    transfer = StockTransferFactory(tenant=tenant, source_warehouse=warehouse, destination_warehouse=warehouse_b, status=TransferStatus.DRAFT)
    response = auth_client.post(f"{tenant_url}transfers/{transfer.pk}/cancel/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["status"] == TransferStatus.CANCELLED