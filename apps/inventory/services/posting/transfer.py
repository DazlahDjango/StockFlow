from django.db import transaction
from django.utils import timezone

from apps.inventory.constants import MovementType, ReferenceType, TransferStatus
from apps.inventory.exceptions import TransferNotFoundError, TransferSameWarehouseError, TransferStateError
from apps.inventory.access.assertions import InventoryAssertions
from apps.inventory.models import StockTransfer, StockTransferLine
from apps.inventory.services.audit.inventory_audit import InventoryAudit
from apps.inventory.services.posting.ledger import LedgerService, MovementRequest

__all__ = ["TransferService"]


class TransferService:
    @classmethod
    @transaction.atomic
    def create_transfer(cls, *, tenant, source_warehouse, destination_warehouse, lines, note="", actor=None, metadata=None):
        InventoryAssertions.assert_warehouses_differ(source_warehouse, destination_warehouse)
        transfer = StockTransfer.objects.for_tenant(tenant).create(tenant=tenant, source_warehouse=source_warehouse, destination_warehouse=destination_warehouse, status=TransferStatus.DRAFT, note=note, created_by_id=getattr(actor, "user_id", None))
        for line in lines:
            StockTransferLine.objects.for_tenant(tenant).create(tenant=tenant, transfer=transfer, product=line["product"], quantity=line["quantity"], created_by_id=getattr(actor, "user_id", None))
        InventoryAudit.record_transfer(transfer=transfer, actor=actor, tenant=tenant, event_code="inventory.transfer_created", metadata=metadata)
        return transfer

    @classmethod
    @transaction.atomic
    def approve_transfer(cls, *, transfer, actor=None, metadata=None):
        transfer = cls._lock_transfer(transfer)
        if transfer.status != TransferStatus.DRAFT:
            raise TransferStateError(details={"status": transfer.status})
        before = transfer.status
        transfer.status = TransferStatus.APPROVED
        transfer.updated_by_id = getattr(actor, "user_id", None)
        transfer.save(update_fields=["status", "updated_by", "updated_at"])
        InventoryAudit.record_transfer(transfer=transfer, actor=actor, tenant=transfer.tenant, event_code="inventory.transfer_approved", before={"status": before}, metadata=metadata)
        return transfer

    @classmethod
    @transaction.atomic
    def complete_transfer(cls, *, transfer, idempotency_key, actor=None, metadata=None):
        transfer = cls._lock_transfer(transfer)
        if transfer.status not in (TransferStatus.APPROVED, TransferStatus.IN_TRANSIT):
            raise TransferStateError(details={"status": transfer.status})
        if transfer.source_warehouse_id == transfer.destination_warehouse_id:
            raise TransferSameWarehouseError()
        lines = list(StockTransferLine.objects.for_tenant(transfer.tenant).filter(transfer=transfer))
        for index, line in enumerate(lines):
            LedgerService.post(MovementRequest(tenant=transfer.tenant, product=line.product, warehouse=transfer.source_warehouse, movement_type=MovementType.TRANSFER_OUT, quantity=line.quantity, reference_type=ReferenceType.TRANSFER, reference_id=str(transfer.pk), idempotency_key=f"{idempotency_key}:{index}:out", actor=actor, metadata={"audit_event": "inventory.transfer_out", **(metadata or {})}))
            LedgerService.post(MovementRequest(tenant=transfer.tenant, product=line.product, warehouse=transfer.destination_warehouse, movement_type=MovementType.TRANSFER_IN, quantity=line.quantity, reference_type=ReferenceType.TRANSFER, reference_id=str(transfer.pk), idempotency_key=f"{idempotency_key}:{index}:in", actor=actor, metadata={"audit_event": "inventory.transfer_in", **(metadata or {})}))
        transfer.status = TransferStatus.COMPLETED
        transfer.completed_at = timezone.now()
        transfer.updated_by_id = getattr(actor, "user_id", None)
        transfer.save(update_fields=["status", "completed_at", "updated_by", "updated_at"])
        InventoryAudit.record_transfer(transfer=transfer, actor=actor, tenant=transfer.tenant, event_code="inventory.transfer_completed", metadata=metadata)
        return transfer

    @classmethod
    @transaction.atomic
    def cancel_transfer(cls, *, transfer, actor=None, metadata=None):
        transfer = cls._lock_transfer(transfer)
        if transfer.status not in (TransferStatus.DRAFT, TransferStatus.PENDING, TransferStatus.APPROVED):
            raise TransferStateError(details={"status": transfer.status})
        before = transfer.status
        transfer.status = TransferStatus.CANCELLED
        transfer.updated_by_id = getattr(actor, "user_id", None)
        transfer.save(update_fields=["status", "updated_by", "updated_at"])
        InventoryAudit.record_transfer(transfer=transfer, actor=actor, tenant=transfer.tenant, event_code="inventory.transfer_cancelled", before={"status": before}, metadata=metadata)
        return transfer

    @staticmethod
    def _lock_transfer(transfer):
        locked = StockTransfer.objects.for_tenant(transfer.tenant).select_for_update().filter(pk=transfer.pk).first()
        if locked is None:
            raise TransferNotFoundError(details={"transfer_id": str(transfer.pk)})
        return locked