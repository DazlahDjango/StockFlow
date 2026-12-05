import pytest
from decimal import Decimal

from apps.inventory.constants import CountStatus
from apps.inventory.exceptions import CountAlreadyPostedError, CountStateError
from apps.inventory.models import StockBalance, StockCount
from apps.inventory.services.counts import CountSessionService, VarianceService
from apps.inventory.tests.factories import StockBalanceFactory, StockCountFactory, StockCountLineFactory

@pytest.mark.django_db
def test_submit_and_post_variance(tenant, product, warehouse, actor):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"))
    
    count = StockCountFactory(tenant=tenant, warehouse=warehouse, status=CountStatus.OPEN)
    StockCountLineFactory(tenant=tenant, count=count, product=product, book_quantity=Decimal("10.00"), counted_quantity=Decimal("8.00"), variance=Decimal("-2.00"))
    
    # Submit
    submitted_count = CountSessionService.submit_count(count=count, entries=[{"product": product, "counted_quantity": Decimal("8.00")}], actor=actor)
    assert submitted_count.status == CountStatus.SUBMITTED
    
    # Review
    reviewed_count = CountSessionService.review_count(count=count, actor=actor)
    assert reviewed_count.status == CountStatus.REVIEWED
    
    # Post
    posted_count = VarianceService.post_variance(count=count, idempotency_key="inventory-idem-count-1", actor=actor)
    assert posted_count.status == CountStatus.POSTED
    
    balance = StockBalance.objects.get(tenant=tenant, product=product, warehouse=warehouse)
    assert balance.quantity_on_hand == Decimal("8.00") # Adjusted down

@pytest.mark.django_db
def test_cannot_post_unreviewed_count(tenant, warehouse, actor):
    count = StockCountFactory(tenant=tenant, warehouse=warehouse, status=CountStatus.SUBMITTED)
    with pytest.raises(CountStateError):
        VarianceService.post_variance(count=count, idempotency_key="inventory-idem-count-2", actor=actor)