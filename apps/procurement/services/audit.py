from apps.common.constants import AuditAction
from apps.common.services.audit import record_audit, record_security_event

__all__ = ["ProcurementAudit", "PROCUREMENT_AUDIT_TARGET_PREFIX"]

PROCUREMENT_AUDIT_TARGET_PREFIX = "procurement"

_FALLBACK_ACTIONS = {
    "procurement.request_created": AuditAction.CREATE,
    "procurement.request_updated": AuditAction.UPDATE,
    "procurement.request_submitted": AuditAction.UPDATE,
    "procurement.request_approved": AuditAction.UPDATE,
    "procurement.request_rejected": AuditAction.UPDATE,
    "procurement.request_cancelled": AuditAction.UPDATE,
    "procurement.request_converted": AuditAction.UPDATE,
    "procurement.request_closed": AuditAction.UPDATE,
    "procurement.request_deleted": AuditAction.SOFT_DELETE,
    "procurement.request_restored": AuditAction.RESTORE,
    "procurement.order_created": AuditAction.CREATE,
    "procurement.order_updated": AuditAction.UPDATE,
    "procurement.order_submitted": AuditAction.UPDATE,
    "procurement.order_approved": AuditAction.UPDATE,
    "procurement.order_rejected": AuditAction.UPDATE,
    "procurement.order_cancelled": AuditAction.UPDATE,
    "procurement.order_closed": AuditAction.UPDATE,
    "procurement.order_partially_received": AuditAction.UPDATE,
    "procurement.order_fully_received": AuditAction.UPDATE,
    "procurement.order_deleted": AuditAction.SOFT_DELETE,
    "procurement.order_restored": AuditAction.RESTORE,
    "procurement.receipt_created": AuditAction.CREATE,
    "procurement.receipt_updated": AuditAction.UPDATE,
    "procurement.receipt_posted": AuditAction.POST,
    "procurement.receipt_partially_posted": AuditAction.POST,
    "procurement.receipt_cancelled": AuditAction.UPDATE,
    "procurement.receipt_reversed": AuditAction.CANCEL,
    "procurement.receipt_deleted": AuditAction.SOFT_DELETE,
    "procurement.receipt_restored": AuditAction.RESTORE,
    "procurement.approval_requested": AuditAction.CREATE,
    "procurement.approval_decided": AuditAction.UPDATE,
    "procurement.approval_escalated": AuditAction.UPDATE,
    "procurement.approval_withdrawn": AuditAction.UPDATE,
    "procurement.approval_expired": AuditAction.UPDATE,
    "procurement.sequence_created": AuditAction.CREATE,
    "procurement.sequence_updated": AuditAction.UPDATE,
    "procurement.sequence_issued": AuditAction.UPDATE,
    "procurement.sequence_reset": AuditAction.UPDATE,
    "procurement.sequence_disabled": AuditAction.UPDATE,
    "procurement.sequence_enabled": AuditAction.UPDATE,
    "procurement.supplier_reference_created": AuditAction.CREATE,
    "procurement.supplier_reference_updated": AuditAction.UPDATE,
    "procurement.supplier_reference_fulfilled": AuditAction.UPDATE,
    "procurement.supplier_reference_cancelled": AuditAction.UPDATE,
    "procurement.settings_created": AuditAction.CREATE,
    "procurement.settings_updated": AuditAction.UPDATE,
    "procurement.settings_reset": AuditAction.UPDATE,
    "procurement.export_generated": AuditAction.EXPORT,
    "procurement.import_completed": AuditAction.IMPORT,
    "procurement.reconciliation_completed": AuditAction.POST,
}


class ProcurementAudit:
    TARGET_REQUEST = f"{PROCUREMENT_AUDIT_TARGET_PREFIX}.purchase_request"
    TARGET_REQUEST_LINE = f"{PROCUREMENT_AUDIT_TARGET_PREFIX}.purchase_request_line"
    TARGET_ORDER = f"{PROCUREMENT_AUDIT_TARGET_PREFIX}.purchase_order"
    TARGET_ORDER_LINE = f"{PROCUREMENT_AUDIT_TARGET_PREFIX}.purchase_order_line"
    TARGET_APPROVAL = f"{PROCUREMENT_AUDIT_TARGET_PREFIX}.approval"
    TARGET_RECEIPT = f"{PROCUREMENT_AUDIT_TARGET_PREFIX}.goods_receipt"
    TARGET_RECEIPT_LINE = f"{PROCUREMENT_AUDIT_TARGET_PREFIX}.goods_receipt_line"
    TARGET_SEQUENCE = f"{PROCUREMENT_AUDIT_TARGET_PREFIX}.sequence"
    TARGET_SUPPLIER_REFERENCE = f"{PROCUREMENT_AUDIT_TARGET_PREFIX}.supplier_order_reference"
    TARGET_SETTINGS = f"{PROCUREMENT_AUDIT_TARGET_PREFIX}.settings"

    @staticmethod
    def _resolve_action(event_code):
        return _FALLBACK_ACTIONS.get(event_code, AuditAction.UPDATE)

    @staticmethod
    def _base_metadata(event_code, metadata):
        payload = {"procurement_event": event_code}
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
    def record_request(cls, *, request_obj, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or request_obj.tenant,
            target_type=cls.TARGET_REQUEST,
            target_id=str(request_obj.pk),
            before=before,
            after=request_obj,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_request_line(cls, *, line, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or line.tenant,
            target_type=cls.TARGET_REQUEST_LINE,
            target_id=str(line.pk),
            before=before,
            after=line,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_order(cls, *, order, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or order.tenant,
            target_type=cls.TARGET_ORDER,
            target_id=str(order.pk),
            before=before,
            after=order,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_order_line(cls, *, line, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or line.tenant,
            target_type=cls.TARGET_ORDER_LINE,
            target_id=str(line.pk),
            before=before,
            after=line,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_approval(cls, *, approval, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or approval.tenant,
            target_type=cls.TARGET_APPROVAL,
            target_id=str(approval.pk),
            before=before,
            after=approval,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_receipt(cls, *, receipt, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or receipt.tenant,
            target_type=cls.TARGET_RECEIPT,
            target_id=str(receipt.pk),
            before=before,
            after=receipt,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_receipt_line(cls, *, line, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or line.tenant,
            target_type=cls.TARGET_RECEIPT_LINE,
            target_id=str(line.pk),
            before=before,
            after=line,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_sequence(cls, *, sequence, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or sequence.tenant,
            target_type=cls.TARGET_SEQUENCE,
            target_id=str(sequence.pk),
            before=before,
            after=sequence,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_supplier_reference(cls, *, reference, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or reference.tenant,
            target_type=cls.TARGET_SUPPLIER_REFERENCE,
            target_id=str(reference.pk),
            before=before,
            after=reference,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_settings(cls, *, settings, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or settings.tenant,
            target_type=cls.TARGET_SETTINGS,
            target_id=str(settings.pk),
            before=before,
            after=settings,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_security(cls, *, actor=None, tenant=None, event_code="procurement.security_event", target=None, metadata=None, request=None):
        return record_security_event(
            action=cls._resolve_action(event_code),
            actor=actor,
            tenant=tenant,
            target=target,
            metadata=cls._base_metadata(event_code, metadata),
            request=request,
        )