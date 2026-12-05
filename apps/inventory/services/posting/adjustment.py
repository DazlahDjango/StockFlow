from django.db import transaction
from django.utils import timezone

from apps.inventory.access.assertions import InventoryAssertions
from apps.inventory.constants import AdjustmentStatus, MovementDirection, MovementType, ReferenceType
from apps.inventory.exceptions import AdjustmentAlreadyPostedError, AdjustmentNotFoundError, AdjustmentStateError
from apps.inventory.models import StockAdjustment, StockAdjustmentLine
from apps.inventory.services.audit.inventory_audit import InventoryAudit
from apps.inventory.services.posting.ledger import LedgerService, MovementRequest

__all__ = ["AdjustmentService"]


class AdjustmentService:
    @classmethod
    @transaction.atomic
    def create_adjustment(cls, *, tenant, warehouse, reason, lines, note="", actor=None, metadata=None):
        InventoryAssertions.assert_reason_active(reason)
        adjustment = StockAdjustment.objects.for_tenant(tenant).create(tenant=tenant, warehouse=warehouse, reason=reason, status=AdjustmentStatus.DRAFT, note=note, created_by_id=getattr(actor, "user_id", None))
        for line in lines:
            StockAdjustmentLine.objects.for_tenant(tenant).create(tenant=tenant, adjustment=adjustment, product=line["product"], quantity=line["quantity"], book_quantity=line.get("book_quantity", 0), created_by_id=getattr(actor, "user_id", None))
        InventoryAudit.record_adjustment(adjustment=adjustment, actor=actor, tenant=tenant, event_code="inventory.adjustment_created", metadata=metadata)
        return adjustment

    @classmethod
    @transaction.atomic
    def approve_adjustment(cls, *, adjustment, actor=None, metadata=None):
        adjustment = cls._lock_adjustment(adjustment)
        if adjustment.status not in (AdjustmentStatus.DRAFT, AdjustmentStatus.PENDING_APPROVAL):
            raise AdjustmentStateError(details={"status": adjustment.status})
        before = adjustment.status
        adjustment.status = AdjustmentStatus.APPROVED
        adjustment.updated_by_id = getattr(actor, "user_id", None)
        adjustment.save(update_fields=["status", "updated_by", "updated_at"])
        InventoryAudit.record_adjustment(adjustment=adjustment, actor=actor, tenant=adjustment.tenant, event_code="inventory.adjustment_approved", before={"status": before}, metadata=metadata)
        return adjustment

    @classmethod
    @transaction.atomic
    def reject_adjustment(cls, *, adjustment, actor=None, metadata=None):
        adjustment = cls._lock_adjustment(adjustment)
        if adjustment.status not in (AdjustmentStatus.DRAFT, AdjustmentStatus.PENDING_APPROVAL):
            raise AdjustmentStateError(details={"status": adjustment.status})
        before = adjustment.status
        adjustment.status = AdjustmentStatus.REJECTED
        adjustment.updated_by_id = getattr(actor, "user_id", None)
        adjustment.save(update_fields=["status", "updated_by", "updated_at"])
        InventoryAudit.record_adjustment(adjustment=adjustment, actor=actor, tenant=adjustment.tenant, event_code="inventory.adjustment_rejected", before={"status": before}, metadata=metadata)
        return adjustment

    @classmethod
    @transaction.atomic
    def post_adjustment(cls, *, adjustment, idempotency_key, actor=None, metadata=None):
        adjustment = cls._lock_adjustment(adjustment)
        if adjustment.status == AdjustmentStatus.POSTED:
            raise AdjustmentAlreadyPostedError(details={"adjustment_id": str(adjustment.pk)})
        if adjustment.status != AdjustmentStatus.APPROVED:
            raise AdjustmentStateError(details={"status": adjustment.status})
        InventoryAssertions.assert_reason_active(adjustment.reason)
        lines = list(StockAdjustmentLine.objects.for_tenant(adjustment.tenant).filter(adjustment=adjustment))
        for index, line in enumerate(lines):
            if line.applied_movement_id is not None:
                continue
            direction_type = MovementType.ADJUSTMENT_IN if line.quantity >= 0 else MovementType.ADJUSTMENT_OUT
            quantity = abs(line.quantity)
            result = LedgerService.post(MovementRequest(tenant=adjustment.tenant, product=line.product, warehouse=adjustment.warehouse, movement_type=direction_type, quantity=quantity, reference_type=ReferenceType.ADJUSTMENT, reference_id=str(adjustment.pk), reason=adjustment.reason, idempotency_key=f"{idempotency_key}:{index}", actor=actor, metadata={"audit_event": "inventory.adjustment_posted", **(metadata or {})}))
            line.applied_movement = result.movement
            line.save(update_fields=["applied_movement", "updated_at"])
        adjustment.status = AdjustmentStatus.POSTED
        adjustment.posted_at = timezone.now()
        adjustment.updated_by_id = getattr(actor, "user_id", None)
        adjustment.save(update_fields=["status", "posted_at", "updated_by", "updated_at"])
        InventoryAudit.record_adjustment(adjustment=adjustment, actor=actor, tenant=adjustment.tenant, event_code="inventory.adjustment_posted", metadata=metadata)
        return adjustment

    @staticmethod
    def _lock_adjustment(adjustment):
        locked = StockAdjustment.objects.for_tenant(adjustment.tenant).select_for_update().filter(pk=adjustment.pk).first()
        if locked is None:
            raise AdjustmentNotFoundError(details={"adjustment_id": str(adjustment.pk)})
        return locked