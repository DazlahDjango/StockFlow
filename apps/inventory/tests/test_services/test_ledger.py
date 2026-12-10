import pytest
from decimal import Decimal
from django.db import IntegrityError

from apps.inventory.constants import MovementDirection, MovementType, ReferenceType
from apps.inventory.exceptions import InsufficientStockError, MovementImmutableError, IdempotencyConflictError
from apps.inventory.services.posting.ledger import LedgerService, MovementRequest
from apps.inventory.services.posting.reversal import ReversalService

@pytest.mark.django_db
def test_ledger_post_inbound(tenant, product, warehouse, actor):
    req = MovementRequest(
        tenant=tenant, product=product, warehouse=warehouse,
        movement_type=MovementType.RECEIPT, quantity=Decimal("15.00"),
        reference_type=ReferenceType.GOODS_RECEIPT, reference_id="PO-1",
        idempotency_key="inventory-idem-ledger-1", actor=actor
    )
    result = LedgerService.post(req)
    assert result.movement.direction == MovementDirection.IN
    assert result.balance.quantity_on_hand == Decimal("15.00")

@pytest.mark.django_db
def test_ledger_post_outbound(tenant, product, warehouse, actor, balance):
    req = MovementRequest(
        tenant=tenant, product=product, warehouse=warehouse,
        movement_type=MovementType.ISSUE, quantity=Decimal("5.00"),
        reference_type=ReferenceType.SALES_ORDER, reference_id="SO-1",
        idempotency_key="inventory-idem-ledger-2", actor=actor
    )
    result = LedgerService.post(req)
    assert result.movement.direction == MovementDirection.OUT
    assert result.balance.quantity_on_hand == Decimal("5.00")

@pytest.mark.django_db
def test_ledger_post_insufficient_stock(tenant, product, warehouse, actor, balance):
    req = MovementRequest(
        tenant=tenant, product=product, warehouse=warehouse,
        movement_type=MovementType.ISSUE, quantity=Decimal("20.00"),
        reference_type=ReferenceType.SALES_ORDER, reference_id="SO-2",
        idempotency_key="inventory-idem-ledger-3", actor=actor
    )
    with pytest.raises(InsufficientStockError):
        LedgerService.post(req)

@pytest.mark.django_db
def test_ledger_idempotency(tenant, product, warehouse, actor):
    req = MovementRequest(
        tenant=tenant, product=product, warehouse=warehouse,
        movement_type=MovementType.RECEIPT, quantity=Decimal("10.00"),
        reference_type=ReferenceType.GOODS_RECEIPT, reference_id="PO-3",
        idempotency_key="inventory-idem-ledger-4", actor=actor
    )
    res1 = LedgerService.post(req)
    res2 = LedgerService.post(req)
    
    assert res1.movement.pk == res2.movement.pk
    assert res2.idempotent_replay is True
    assert res2.balance.quantity_on_hand == Decimal("10.00") # Not 20

@pytest.mark.django_db
def test_ledger_movement_immutability(tenant, product, warehouse, actor):
    req = MovementRequest(
        tenant=tenant, product=product, warehouse=warehouse,
        movement_type=MovementType.RECEIPT, quantity=Decimal("5.00"),
        reference_type=ReferenceType.GOODS_RECEIPT, reference_id="PO-4",
        idempotency_key="inventory-idem-ledger-5", actor=actor
    )
    result = LedgerService.post(req)
    
    # Try to save again
    with pytest.raises(MovementImmutableError):
        result.movement.quantity = Decimal("10.00")
        result.movement.save()

    # Try to delete
    with pytest.raises(MovementImmutableError):
        result.movement.delete()


@pytest.mark.django_db
def test_reversing_outbound_movement_restores_balance(tenant, product, warehouse, actor, balance):
    issue = LedgerService.post(MovementRequest(
        tenant=tenant,
        product=product,
        warehouse=warehouse,
        movement_type=MovementType.ISSUE,
        quantity=Decimal("5.00"),
        reference_type=ReferenceType.SALES_ORDER,
        reference_id="SO-6",
        idempotency_key="inventory-idem-ledger-6",
        actor=actor,
    ))

    reversal = ReversalService.reverse_movement(
        movement=issue.movement,
        idempotency_key="inventory-idem-reversal-6",
        actor=actor,
    )

    assert reversal.movement.direction == MovementDirection.IN
    assert reversal.balance.quantity_on_hand == Decimal("10.00")