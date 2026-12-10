from apps.inventory.constants import MovementType, ReferenceType
from apps.inventory.services.audit.inventory_audit import InventoryAudit
from apps.inventory.services.posting.ledger import LedgerService, MovementRequest

__all__ = ["IssueService"]


class IssueService:
    @classmethod
    def post(cls, request):
        return LedgerService.post(request)

    @classmethod
    def post_issue(cls, *, tenant, product, warehouse, quantity, reference_id, reason=None, note="", occurred_at=None, idempotency_key, actor=None, metadata=None):
        request = MovementRequest(
            tenant=tenant,
            product=product,
            warehouse=warehouse,
            movement_type=MovementType.ISSUE,
            quantity=quantity,
            reference_type=ReferenceType.SALES_ORDER,
            reference_id=reference_id,
            occurred_at=occurred_at,
            reason=reason,
            note=note,
            idempotency_key=idempotency_key,
            actor=actor,
            metadata={"audit_event": "inventory.issue_posted", **(metadata or {})},
        )
        result = LedgerService.post(request)
        InventoryAudit.record(event_code="inventory.issue_posted", actor=actor, tenant=tenant, target_type=InventoryAudit.TARGET_MOVEMENT, target_id=str(result.movement.pk), metadata={"reference_id": reference_id, **(metadata or {})})
        return result