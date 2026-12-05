import pytest
from decimal import Decimal

from apps.inventory.constants import MovementType, TransferStatus
from apps.inventory.exceptions import InsufficientStockError, TransferStateError
from apps.inventory.models import StockBalance, StockTransfer
from apps.inventory.services.posting.transfer import TransferService
from apps.inventory.tests.factories import StockBalanceFactory, StockTransferFactory, StockTransferLineFactory

@pytest.mark.django_db
def test_complete_transfer(tenant, product, warehouse, warehouse_b, actor):
    # Setup stock in source warehouse
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"))
    
    transfer = StockTransferFactory(tenant=tenant, source_warehouse=warehouse, destination_warehouse=warehouse_b, status=TransferStatus.APPROVED)
    StockTransferLineFactory(tenant=tenant, transfer=transfer, product=product, quantity=Decimal("4.00"))
    
    completed_transfer = TransferService.complete_transfer(transfer=transfer, idempotency_key="inventory-idem-tx-1", actor=actor)
    
    source_bal = StockBalance.objects.get(tenant=tenant, product=product, warehouse=warehouse)
    dest_bal = StockBalance.objects.get(tenant=tenant, product=product, warehouse=warehouse_b)
    
    assert source_bal.quantity_on_hand == Decimal("6.00")
    assert dest_bal.quantity_on_hand == Decimal("4.00")
    assert completed_transfer.status == TransferStatus.COMPLETED

@pytest.mark.django_db
def test_complete_transfer_insufficient(tenant, product, warehouse, warehouse_b, actor):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("2.00"))
    
    transfer = StockTransferFactory(tenant=tenant, source_warehouse=warehouse, destination_warehouse=warehouse_b, status=TransferStatus.APPROVED)
    StockTransferLineFactory(tenant=tenant, transfer=transfer, product=product, quantity=Decimal("4.00"))
    
    with pytest.raises(InsufficientStockError):
        TransferService.complete_transfer(transfer=transfer, idempotency_key="inventory-idem-tx-2", actor=actor)

@pytest.mark.django_db
def test_cancel_transfer(tenant, warehouse, warehouse_b, actor):
    transfer = StockTransferFactory(tenant=tenant, source_warehouse=warehouse, destination_warehouse=warehouse_b, status=TransferStatus.DRAFT)
    cancelled_transfer = TransferService.cancel_transfer(transfer=transfer, actor=actor)
    assert cancelled_transfer.status == TransferStatus.CANCELLED

@pytest.mark.django_db
def test_cannot_complete_cancelled_transfer(tenant, warehouse, warehouse_b, actor):
    transfer = StockTransferFactory(tenant=tenant, source_warehouse=warehouse, destination_warehouse=warehouse_b, status=TransferStatus.CANCELLED)
    with pytest.raises(TransferStateError):
        TransferService.complete_transfer(transfer=transfer, idempotency_key="inventory-idem-tx-3", actor=actor)