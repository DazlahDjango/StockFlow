from dataclasses import dataclass, field

from django.db import transaction
from django.utils import timezone

from apps.inventory.constants import CountStatus, ReferenceType, MovementType
from apps.inventory.exceptions import CountAlreadyPostedError, CountNotFoundError, CountStateError
from apps.inventory.models import StockCount, StockCountLine
from apps.inventory.services.audit.inventory_audit import InventoryAudit
from apps.inventory.services.posting.ledger import LedgerService, MovementRequest

__all__ = ["VarianceService", "VarianceEntry", "VarianceReport"]


@dataclass(frozen=True)
class VarianceEntry:
    product_id: str
    book_quantity: str
    counted_quantity: str
    variance: str


@dataclass(frozen=True)
class VarianceReport:
    count_id: str
    entries: list
    total_positive: str
    total_negative: str
    has_variance: bool


class VarianceService:
    @classmethod
    def report(cls, *, count):
        lines = StockCountLine.objects.for_tenant(count.tenant).active().filter(count=count)
        entries = []
        total_positive = 0
        total_negative = 0
        for line in lines.iterator():
            entries.append(VarianceEntry(product_id=str(line.product_id), book_quantity=str(line.book_quantity), counted_quantity=str(line.counted_quantity), variance=str(line.variance)))
            if line.variance > 0:
                total_positive = total_positive + line.variance
            elif line.variance < 0:
                total_negative = total_negative + line.variance
        return VarianceReport(count_id=str(count.pk), entries=entries, total_positive=str(total_positive), total_negative=str(total_negative), has_variance=(total_positive + total_negative) != 0)

    @classmethod
    @transaction.atomic
    def post_variance(cls, *, count, idempotency_key, reason=None, note="", actor=None, metadata=None):
        locked = cls._lock_count(count)
        if locked.status == CountStatus.POSTED:
            raise CountAlreadyPostedError(details={"count_id": str(locked.pk)})
        if locked.status != CountStatus.REVIEWED:
            raise CountStateError(details={"status": locked.status})
        lines = list(StockCountLine.objects.for_tenant(locked.tenant).select_for_update().filter(count=locked))
        for index, line in enumerate(lines):
            if line.variance == 0:
                continue
            if line.applied_movement_id is not None:
                continue
            movement_type = MovementType.ADJUSTMENT_IN if line.variance > 0 else MovementType.ADJUSTMENT_OUT
            quantity = abs(line.variance)
            result = LedgerService.post(MovementRequest(tenant=locked.tenant, product=line.product, warehouse=locked.warehouse, movement_type=movement_type, quantity=quantity, reference_type=ReferenceType.COUNT, reference_id=str(locked.pk), reason=reason, note=note, idempotency_key=f"{idempotency_key}:{index}", actor=actor, metadata={"audit_event": "inventory.count_posted", "product_id": str(line.product_id), **(metadata or {})}))
            line.applied_movement = result.movement
            line.save(update_fields=["applied_movement", "updated_at"])
        locked.status = CountStatus.POSTED
        locked.posted_at = timezone.now()
        locked.updated_by_id = getattr(actor, "user_id", None)
        locked.save(update_fields=["status", "posted_at", "updated_by", "updated_at"])
        InventoryAudit.record_count(count=locked, actor=actor, tenant=locked.tenant, event_code="inventory.count_posted", metadata=metadata)
        return locked

    @staticmethod
    def _lock_count(count):
        locked = StockCount.objects.for_tenant(count.tenant).select_for_update().filter(pk=count.pk).first()
        if locked is None:
            raise CountNotFoundError(details={"count_id": str(count.pk)})
        return locked