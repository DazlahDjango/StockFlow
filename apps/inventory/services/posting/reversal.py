from django.db import transaction

from apps.inventory.constants import MovementDirection, MovementType, ReferenceType
from apps.inventory.exceptions import MovementImmutableError
from apps.inventory.models import StockMovement
from apps.inventory.services.audit.inventory_audit import InventoryAudit
from apps.inventory.services.posting.ledger import LedgerService, MovementRequest

__all__ = ["ReversalService"]


class ReversalService:
    @classmethod
    @transaction.atomic
    def reverse_movement(cls, *, movement, idempotency_key, actor=None, note="", metadata=None):
        if movement is None or movement.pk is None:
            raise MovementImmutableError("Original movement is required.")
        if movement.direction == MovementDirection.OUT:
            reversal_type = MovementType.RECEIPT
        elif movement.direction == MovementDirection.IN:
            reversal_type = MovementType.ISSUE
        else:
            raise MovementImmutableError("Only inbound and outbound movements can be reversed.")
        return LedgerService.post(MovementRequest(
            tenant=movement.tenant,
            product=movement.product,
            warehouse=movement.warehouse,
            movement_type=reversal_type,
            quantity=movement.quantity,
            reference_type=ReferenceType.REVERSAL,
            reference_id=str(movement.pk),
            reason=None,
            note=note,
            occurred_at=None,
            idempotency_key=idempotency_key,
            actor=actor,
            metadata={"audit_event": "inventory.movement_reversed", "reversed_movement_id": str(movement.pk), "reversed_direction": movement.direction, **(metadata or {})},
        ))