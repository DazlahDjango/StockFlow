from apps.common.constants import AuditAction
from apps.common.services.audit import record_audit, record_security_event

__all__ = ["InventoryAudit", "INVENTORY_AUDIT_TARGET_PREFIX"]

INVENTORY_AUDIT_TARGET_PREFIX = "inventory"

_FALLBACK_ACTIONS = {
    "inventory.receipt_posted": AuditAction.POST,
    "inventory.issue_posted": AuditAction.POST,
    "inventory.transfer_created": AuditAction.CREATE,
    "inventory.transfer_approved": AuditAction.APPROVE,
    "inventory.transfer_completed": AuditAction.POST,
    "inventory.transfer_cancelled": AuditAction.CANCEL,
    "inventory.adjustment_created": AuditAction.CREATE,
    "inventory.adjustment_approved": AuditAction.APPROVE,
    "inventory.adjustment_rejected": AuditAction.REJECT,
    "inventory.adjustment_posted": AuditAction.POST,
    "inventory.adjustment_cancelled": AuditAction.CANCEL,
    "inventory.count_opened": AuditAction.CREATE,
    "inventory.count_submitted": AuditAction.UPDATE,
    "inventory.count_reviewed": AuditAction.UPDATE,
    "inventory.count_posted": AuditAction.POST,
    "inventory.count_cancelled": AuditAction.CANCEL,
    "inventory.reservation_created": AuditAction.CREATE,
    "inventory.reservation_committed": AuditAction.POST,
    "inventory.reservation_released": AuditAction.CANCEL,
    "inventory.reservation_expired": AuditAction.CANCEL,
    "inventory.reason_created": AuditAction.CREATE,
    "inventory.reason_updated": AuditAction.UPDATE,
    "inventory.reason_deactivated": AuditAction.UPDATE,
    "inventory.reconciliation_completed": AuditAction.POST,
    "inventory.export_generated": AuditAction.EXPORT,
}


class InventoryAudit:
    TARGET_MOVEMENT = f"{INVENTORY_AUDIT_TARGET_PREFIX}.stock_movement"
    TARGET_BALANCE = f"{INVENTORY_AUDIT_TARGET_PREFIX}.stock_balance"
    TARGET_RESERVATION = f"{INVENTORY_AUDIT_TARGET_PREFIX}.stock_reservation"
    TARGET_TRANSFER = f"{INVENTORY_AUDIT_TARGET_PREFIX}.stock_transfer"
    TARGET_ADJUSTMENT = f"{INVENTORY_AUDIT_TARGET_PREFIX}.stock_adjustment"
    TARGET_COUNT = f"{INVENTORY_AUDIT_TARGET_PREFIX}.stock_count"
    TARGET_REASON = f"{INVENTORY_AUDIT_TARGET_PREFIX}.stock_movement_reason"
    TARGET_REFERENCE = f"{INVENTORY_AUDIT_TARGET_PREFIX}.movement_reference"

    @staticmethod
    def _resolve_action(event_code):
        return _FALLBACK_ACTIONS.get(event_code, AuditAction.UPDATE)

    @staticmethod
    def _base_metadata(event_code, metadata):
        payload = {"inventory_event": event_code}
        if metadata:
            payload.update(metadata)
        return payload

    @classmethod
    def record(cls, *, event_code, actor=None, tenant=None, target_type=None, target_id=None, before=None, after=None, metadata=None, request=None):
        return record_audit(
            action=cls._resolve_action(event_code),
            actor=actor,
            tenant=tenant,
            target_type=target_type,
            target_id=target_id,
            before=before,
            after=after,
            metadata=cls._base_metadata(event_code, metadata),
            request=request,
        )

    @classmethod
    def record_movement(cls, *, movement, actor=None, tenant=None, event_code="inventory.movement_recorded", metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or movement.tenant,
            target_type=cls.TARGET_MOVEMENT,
            target_id=str(movement.pk),
            after=movement,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_balance(cls, *, balance, actor=None, tenant=None, before=None, event_code="inventory.balance_updated", metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or balance.tenant,
            target_type=cls.TARGET_BALANCE,
            target_id=str(balance.pk),
            before=before,
            after=balance,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_reservation(cls, *, reservation, actor=None, tenant=None, event_code, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or reservation.tenant,
            target_type=cls.TARGET_RESERVATION,
            target_id=str(reservation.pk),
            after=reservation,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_transfer(cls, *, transfer, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or transfer.tenant,
            target_type=cls.TARGET_TRANSFER,
            target_id=str(transfer.pk),
            before=before,
            after=transfer,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_adjustment(cls, *, adjustment, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or adjustment.tenant,
            target_type=cls.TARGET_ADJUSTMENT,
            target_id=str(adjustment.pk),
            before=before,
            after=adjustment,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_count(cls, *, count, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or count.tenant,
            target_type=cls.TARGET_COUNT,
            target_id=str(count.pk),
            before=before,
            after=count,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_reason(cls, *, reason, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or reason.tenant,
            target_type=cls.TARGET_REASON,
            target_id=str(reason.pk),
            before=before,
            after=reason,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_security(cls, *, actor=None, tenant=None, event_code="inventory.security_event", target=None, metadata=None, request=None):
        return record_security_event(
            action=cls._resolve_action(event_code),
            actor=actor,
            tenant=tenant,
            target=target,
            metadata=cls._base_metadata(event_code, metadata),
            request=request,
        )