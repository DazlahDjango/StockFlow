import pytest
from decimal import Decimal

from apps.inventory.constants import AdjustmentStatus, MovementType, ReferenceType
from apps.inventory.exceptions import AdjustmentAlreadyPostedError, AdjustmentStateError
from apps.inventory.models import StockBalance
from apps.inventory.services.posting.adjustment import AdjustmentService
from apps.inventory.tests.factories import StockAdjustmentFactory, StockAdjustmentLineFactory, StockBalanceFactory

@pytest.mark.django_db
def test_post_adjustment(tenant, product, warehouse, actor, reason):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"))
    
    adjustment = StockAdjustmentFactory(tenant=tenant, warehouse=warehouse, reason=reason, status=AdjustmentStatus.APPROVED)
    # Quantity is the delta. Positive means add stock.
    StockAdjustmentLineFactory(tenant=tenant, adjustment=adjustment, product=product, quantity=Decimal("5.00"), book_quantity=Decimal("10.00"))
    
    posted_adjustment = AdjustmentService.post_adjustment(adjustment=adjustment, idempotency_key="inventory-idem-adj-1", actor=actor)
    
    balance = StockBalance.objects.get(tenant=tenant, product=product, warehouse=warehouse)
    assert balance.quantity_on_hand == Decimal("15.00")
    assert posted_adjustment.status == AdjustmentStatus.POSTED

@pytest.mark.django_db
def test_cannot_post_draft_adjustment(tenant, warehouse, actor, reason):
    adjustment = StockAdjustmentFactory(tenant=tenant, warehouse=warehouse, reason=reason, status=AdjustmentStatus.DRAFT)
    with pytest.raises(AdjustmentStateError):
        AdjustmentService.post_adjustment(adjustment=adjustment, idempotency_key="inventory-idem-adj-2", actor=actor)
        
@pytest.mark.django_db
def test_already_posted_adjustment(tenant, product, warehouse, actor, reason):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"))
    adjustment = StockAdjustmentFactory(tenant=tenant, warehouse=warehouse, reason=reason, status=AdjustmentStatus.APPROVED)
    StockAdjustmentLineFactory(tenant=tenant, adjustment=adjustment, product=product, quantity=Decimal("2.00"), book_quantity=Decimal("10.00"))
    
    AdjustmentService.post_adjustment(adjustment=adjustment, idempotency_key="inventory-idem-adj-3", actor=actor)
    
    with pytest.raises(AdjustmentAlreadyPostedError):
        AdjustmentService.post_adjustment(adjustment=adjustment, idempotency_key="inventory-idem-adj-4", actor=actor)