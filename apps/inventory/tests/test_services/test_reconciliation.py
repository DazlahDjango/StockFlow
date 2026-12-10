import pytest
from decimal import Decimal

from apps.inventory.constants import MovementDirection, MovementType, ReferenceType
from apps.inventory.services.reconciliation import LedgerInvariants, ReconciliationService
from apps.inventory.tests.factories import StockBalanceFactory, StockMovementFactory

@pytest.mark.django_db
def test_invariants_healthy(tenant, product, warehouse, actor):
    # Create 10 in
    StockMovementFactory(tenant=tenant, product=product, warehouse=warehouse, direction=MovementDirection.IN, quantity=Decimal("10.00"))
    # Create balance 10
    balance = StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"))
    
    violations = LedgerInvariants.check_balance(balance)
    assert len(violations) == 0

@pytest.mark.django_db
def test_invariants_drift(tenant, product, warehouse):
    # Ledger says 10
    StockMovementFactory(tenant=tenant, product=product, warehouse=warehouse, direction=MovementDirection.IN, quantity=Decimal("10.00"))
    # Balance says 8 (corrupted)
    balance = StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("8.00"))
    
    violations = LedgerInvariants.check_balance(balance)
    assert len(violations) == 1
    assert violations[0].code == "on_hand_drift"

@pytest.mark.django_db
def test_reconciliation_repair(tenant, product, warehouse, actor):
    StockMovementFactory(tenant=tenant, product=product, warehouse=warehouse, direction=MovementDirection.IN, quantity=Decimal("10.00"))
    balance = StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("8.00"))
    
    ReconciliationService.repair_from_ledger(balance=balance, actor=actor)
    
    balance.refresh_from_db()
    assert balance.quantity_on_hand == Decimal("10.00")