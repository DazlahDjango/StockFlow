# apps/sales/services/sales_audit/sales_audit.py

from apps.common.constants import AuditAction
from apps.common.services.audit import record_audit, record_security_event
from apps.sales.constants import SalesEventType

__all__ = ["SalesAudit", "SALES_AUDIT_TARGET_PREFIX"]

SALES_AUDIT_TARGET_PREFIX = "sales"

_FALLBACK_ACTIONS = {
    SalesEventType.ORDER_CREATED: AuditAction.CREATE,
    SalesEventType.ORDER_UPDATED: AuditAction.UPDATE,
    SalesEventType.ORDER_SUBMITTED: AuditAction.UPDATE,
    SalesEventType.ORDER_APPROVED: AuditAction.UPDATE,
    SalesEventType.ORDER_REJECTED: AuditAction.UPDATE,
    SalesEventType.ORDER_CONFIRMED: AuditAction.UPDATE,
    SalesEventType.ORDER_ON_HOLD: AuditAction.UPDATE,
    SalesEventType.ORDER_RELEASED: AuditAction.UPDATE,
    SalesEventType.ORDER_CANCELLED: AuditAction.UPDATE,
    SalesEventType.ORDER_EXPIRED: AuditAction.UPDATE,
    SalesEventType.RESERVATION_CREATED: AuditAction.CREATE,
    SalesEventType.RESERVATION_RELEASED: AuditAction.UPDATE,
    SalesEventType.RESERVATION_EXPIRED: AuditAction.UPDATE,
    SalesEventType.FULFILMENT_STARTED: AuditAction.UPDATE,
    SalesEventType.FULFILMENT_PICKED: AuditAction.UPDATE,
    SalesEventType.FULFILMENT_PACKED: AuditAction.UPDATE,
    SalesEventType.DISPATCH_CREATED: AuditAction.CREATE,
    SalesEventType.DISPATCH_IN_TRANSIT: AuditAction.UPDATE,
    SalesEventType.DISPATCH_DELIVERED: AuditAction.UPDATE,
    SalesEventType.DISPATCH_FAILED: AuditAction.UPDATE,
    SalesEventType.RETURN_REQUESTED: AuditAction.CREATE,
    SalesEventType.RETURN_APPROVED: AuditAction.UPDATE,
    SalesEventType.RETURN_REJECTED: AuditAction.UPDATE,
    SalesEventType.RETURN_RECEIVED: AuditAction.UPDATE,
    SalesEventType.RETURN_RESTOCKED: AuditAction.UPDATE,
    SalesEventType.RETURN_WRITTEN_OFF: AuditAction.UPDATE,
    SalesEventType.STOCK_ISSUED: AuditAction.POST,
    SalesEventType.STOCK_RESTORED: AuditAction.POST,
}


class SalesAudit:
    TARGET_ORDER = f"{SALES_AUDIT_TARGET_PREFIX}.sales_order"
    TARGET_ORDER_LINE = f"{SALES_AUDIT_TARGET_PREFIX}.sales_order_line"
    TARGET_RESERVATION = f"{SALES_AUDIT_TARGET_PREFIX}.reservation"
    TARGET_FULFILMENT = f"{SALES_AUDIT_TARGET_PREFIX}.fulfilment"
    TARGET_DISPATCH = f"{SALES_AUDIT_TARGET_PREFIX}.dispatch"
    TARGET_CANCELLATION = f"{SALES_AUDIT_TARGET_PREFIX}.cancellation"
    TARGET_RETURN = f"{SALES_AUDIT_TARGET_PREFIX}.return_order"
    TARGET_RETURN_LINE = f"{SALES_AUDIT_TARGET_PREFIX}.return_order_line"
    TARGET_CUSTOMER = f"{SALES_AUDIT_TARGET_PREFIX}.customer"
    TARGET_CUSTOMER_CONTACT = f"{SALES_AUDIT_TARGET_PREFIX}.customer_contact"
    TARGET_POLICY = f"{SALES_AUDIT_TARGET_PREFIX}.sales_policy"
    TARGET_NOTE = f"{SALES_AUDIT_TARGET_PREFIX}.sales_note"

    @staticmethod
    def _resolve_action(event_code):
        return _FALLBACK_ACTIONS.get(event_code, AuditAction.UPDATE)

    @staticmethod
    def _base_metadata(event_code, metadata):
        payload = {"sales_event": event_code}
        if metadata:
            payload.update(metadata)
        return payload

    @classmethod
    def record(cls, *, event_code, actor=None, tenant=None, target_type=None, target_id=None, before=None, after=None, metadata=None, request=None):
        if actor is not None and not hasattr(actor, "_meta") and not hasattr(actor, "user"):
            from apps.accounts.models import User

            actor = User.objects.get(pk=actor)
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
    def record_reservation(cls, *, reservation, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or reservation.tenant,
            target_type=cls.TARGET_RESERVATION,
            target_id=str(reservation.pk),
            before=before,
            after=reservation,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_fulfilment(cls, *, fulfilment, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or fulfilment.tenant,
            target_type=cls.TARGET_FULFILMENT,
            target_id=str(fulfilment.pk),
            before=before,
            after=fulfilment,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_dispatch(cls, *, dispatch, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or dispatch.tenant,
            target_type=cls.TARGET_DISPATCH,
            target_id=str(dispatch.pk),
            before=before,
            after=dispatch,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_cancellation(cls, *, cancellation, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or cancellation.tenant,
            target_type=cls.TARGET_CANCELLATION,
            target_id=str(cancellation.pk),
            before=before,
            after=cancellation,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_return(cls, *, return_order, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or return_order.tenant,
            target_type=cls.TARGET_RETURN,
            target_id=str(return_order.pk),
            before=before,
            after=return_order,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_return_line(cls, *, return_line, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or return_line.tenant,
            target_type=cls.TARGET_RETURN_LINE,
            target_id=str(return_line.pk),
            before=before,
            after=return_line,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_customer(cls, *, customer, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or customer.tenant,
            target_type=cls.TARGET_CUSTOMER,
            target_id=str(customer.pk),
            before=before,
            after=customer,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_customer_contact(cls, *, contact, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or contact.tenant,
            target_type=cls.TARGET_CUSTOMER_CONTACT,
            target_id=str(contact.pk),
            before=before,
            after=contact,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_policy(cls, *, policy, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or policy.tenant,
            target_type=cls.TARGET_POLICY,
            target_id=str(policy.pk),
            before=before,
            after=policy,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_note(cls, *, note, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or note.tenant,
            target_type=cls.TARGET_NOTE,
            target_id=str(note.pk),
            before=before,
            after=note,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_security(cls, *, actor=None, tenant=None, event_code="sales.security_event", target=None, metadata=None, request=None):
        return record_security_event(
            action=cls._resolve_action(event_code),
            actor=actor,
            tenant=tenant,
            target=target,
            metadata=cls._base_metadata(event_code, metadata),
            request=request,
        )