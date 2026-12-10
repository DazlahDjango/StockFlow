import pytest
from decimal import Decimal

from apps.inventory.constants import AdjustmentStatus, CountStatus, MovementType, ReferenceType, TransferStatus
from apps.inventory.tests.factories import (
    StockAdjustmentFactory,
    StockAdjustmentLineFactory,
    StockBalanceFactory,
    StockCountFactory,
    StockCountLineFactory,
    StockMovementReasonFactory,
    StockReservationFactory,
    StockTransferFactory,
    StockTransferLineFactory,
)

@pytest.fixture
def reason(tenant):
    return StockMovementReasonFactory(tenant=tenant, movement_type=MovementType.ADJUSTMENT_IN, code="TEST-IN")

@pytest.fixture
def reason_out(tenant):
    return StockMovementReasonFactory(tenant=tenant, movement_type=MovementType.ADJUSTMENT_OUT, code="TEST-OUT")

@pytest.fixture
def balance(tenant, product, warehouse):
    return StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"), quantity_reserved=Decimal("0.00"))

@pytest.fixture
def reservation(tenant, product, warehouse):
    return StockReservationFactory(tenant=tenant, product=product, warehouse=warehouse, quantity=Decimal("2.00"))

@pytest.fixture
def transfer(tenant, product, warehouse, warehouse_b):
    transfer = StockTransferFactory(tenant=tenant, source_warehouse=warehouse, destination_warehouse=warehouse_b, status=TransferStatus.APPROVED)
    StockTransferLineFactory(tenant=tenant, transfer=transfer, product=product, quantity=Decimal("3.00"))
    return transfer

@pytest.fixture
def adjustment(tenant, product, warehouse, reason):
    adjustment = StockAdjustmentFactory(tenant=tenant, warehouse=warehouse, reason=reason, status=AdjustmentStatus.APPROVED)
    StockAdjustmentLineFactory(tenant=tenant, adjustment=adjustment, product=product, quantity=Decimal("5.00"), book_quantity=Decimal("10.00"))
    return adjustment

@pytest.fixture
def count(tenant, product, warehouse):
    count = StockCountFactory(tenant=tenant, warehouse=warehouse, status=CountStatus.REVIEWED)
    StockCountLineFactory(tenant=tenant, count=count, product=product, book_quantity=Decimal("10.00"), counted_quantity=Decimal("8.00"), variance=Decimal("-2.00"))
    return count