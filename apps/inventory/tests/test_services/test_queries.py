import pytest
from decimal import Decimal

from apps.inventory.services.queries import StockLookup, MovementHistory
from apps.inventory.tests.factories import StockBalanceFactory, StockMovementFactory

@pytest.mark.django_db
def test_stock_lookup(tenant, product, warehouse):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("15.00"), quantity_reserved=Decimal("5.00"))
    
    assert StockLookup.on_hand(tenant, product, warehouse) == Decimal("15.00")
    assert StockLookup.reserved(tenant, product, warehouse) == Decimal("5.00")
    assert StockLookup.available(tenant, product, warehouse) == Decimal("10.00")

@pytest.mark.django_db
def test_movement_history(tenant, product, warehouse):
    StockMovementFactory(tenant=tenant, product=product, warehouse=warehouse, direction="in", quantity=Decimal("5.00"))
    StockMovementFactory(tenant=tenant, product=product, warehouse=warehouse, direction="in", quantity=Decimal("5.00"))
    
    steps = MovementHistory.balance_explanation(tenant, product, warehouse)
    assert len(steps["steps"]) == 2
    assert steps["final_balance"] == "10.0000"