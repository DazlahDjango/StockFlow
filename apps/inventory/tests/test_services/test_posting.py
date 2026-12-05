import pytest
from decimal import Decimal

@pytest.mark.django_db
def test_post_receipt(tenant, actor, product, warehouse):
    from apps.inventory.services.posting import ReceiptService
    from apps.inventory.models import StockBalance

    result = ReceiptService.post_receipt(
        tenant=tenant,
        product=product,
        warehouse=warehouse,
        quantity=Decimal("10.0000"),
        reference_id="PO-123",
        idempotency_key="inventory-idem-test-1",
        actor=actor
    )
    assert result.movement.quantity == Decimal("10.0000")
    assert result.movement.movement_type == "receipt"
    assert result.balance.quantity_on_hand == Decimal("10.0000")

    balance = StockBalance.objects.get(pk=result.balance.pk)
    assert balance.quantity_on_hand == Decimal("10.0000")

@pytest.mark.django_db
def test_post_receipt_idempotent(tenant, actor, product, warehouse):
    from apps.inventory.services.posting import ReceiptService

    # First call
    r1 = ReceiptService.post_receipt(
        tenant=tenant, product=product, warehouse=warehouse,
        quantity=Decimal("5.0000"), reference_id="PO-123",
        idempotency_key="inventory-idem-test-2", actor=actor
    )
    # Second call with same key
    r2 = ReceiptService.post_receipt(
        tenant=tenant, product=product, warehouse=warehouse,
        quantity=Decimal("5.0000"), reference_id="PO-123",
        idempotency_key="inventory-idem-test-2", actor=actor
    )
    assert r1.movement.pk == r2.movement.pk
    assert r2.idempotent_replay is True

@pytest.mark.django_db
def test_post_issue_insufficient_stock(tenant, actor, product, warehouse):
    from apps.inventory.services.posting import IssueService
    from apps.inventory.exceptions import InsufficientStockError

    with pytest.raises(InsufficientStockError):
        IssueService.post_issue(
            tenant=tenant, product=product, warehouse=warehouse,
            quantity=Decimal("10.0000"), reference_id="SO-123",
            idempotency_key="inventory-idem-test-3", actor=actor
        )