# apps/sales/services/order/order_status_transition.py

from apps.sales.constants import SalesOrderStatus, SalesEventType
from apps.sales.exceptions import InvalidStatusTransition, OrderNotFound
from apps.sales.models import SalesOrder
from apps.sales.services.sales_audit.sales_audit import SalesAudit

__all__ = ["OrderStatusTransitionService"]


_ALLOWED_TRANSITIONS = {
    SalesOrderStatus.DRAFT: {
        SalesOrderStatus.PENDING_APPROVAL,
        SalesOrderStatus.CONFIRMED,
        SalesOrderStatus.CANCELLED,
        SalesOrderStatus.ON_HOLD,
    },
    SalesOrderStatus.PENDING_APPROVAL: {
        SalesOrderStatus.APPROVED,
        SalesOrderStatus.CANCELLED,
        SalesOrderStatus.DRAFT,
        SalesOrderStatus.ON_HOLD,
    },
    SalesOrderStatus.APPROVED: {
        SalesOrderStatus.CONFIRMED,
        SalesOrderStatus.CANCELLED,
        SalesOrderStatus.ON_HOLD,
    },
    SalesOrderStatus.CONFIRMED: {
        SalesOrderStatus.PARTIALLY_RESERVED,
        SalesOrderStatus.RESERVED,
        SalesOrderStatus.CANCELLED,
        SalesOrderStatus.ON_HOLD,
        SalesOrderStatus.EXPIRED,
    },
    SalesOrderStatus.PARTIALLY_RESERVED: {
        SalesOrderStatus.RESERVED,
        SalesOrderStatus.PARTIALLY_FULFILLED,
        SalesOrderStatus.CANCELLED,
        SalesOrderStatus.ON_HOLD,
        SalesOrderStatus.EXPIRED,
    },
    SalesOrderStatus.RESERVED: {
        SalesOrderStatus.PARTIALLY_FULFILLED,
        SalesOrderStatus.FULFILLED,
        SalesOrderStatus.PARTIALLY_DISPATCHED,
        SalesOrderStatus.CANCELLED,
        SalesOrderStatus.ON_HOLD,
        SalesOrderStatus.EXPIRED,
    },
    SalesOrderStatus.PARTIALLY_FULFILLED: {
        SalesOrderStatus.FULFILLED,
        SalesOrderStatus.PARTIALLY_DISPATCHED,
        SalesOrderStatus.CANCELLED,
        SalesOrderStatus.ON_HOLD,
    },
    SalesOrderStatus.FULFILLED: {
        SalesOrderStatus.PARTIALLY_DISPATCHED,
        SalesOrderStatus.DISPATCHED,
        SalesOrderStatus.CANCELLED,
    },
    SalesOrderStatus.PARTIALLY_DISPATCHED: {
        SalesOrderStatus.DISPATCHED,
        SalesOrderStatus.COMPLETED,
    },
    SalesOrderStatus.DISPATCHED: {
        SalesOrderStatus.COMPLETED,
        SalesOrderStatus.PARTIALLY_RETURNED,
        SalesOrderStatus.RETURNED,
    },
    SalesOrderStatus.COMPLETED: {
        SalesOrderStatus.PARTIALLY_RETURNED,
        SalesOrderStatus.RETURNED,
    },
    SalesOrderStatus.PARTIALLY_RETURNED: {
        SalesOrderStatus.RETURNED,
    },
    SalesOrderStatus.ON_HOLD: {
        SalesOrderStatus.DRAFT,
        SalesOrderStatus.PENDING_APPROVAL,
        SalesOrderStatus.APPROVED,
        SalesOrderStatus.CONFIRMED,
        SalesOrderStatus.CANCELLED,
    },
    SalesOrderStatus.CANCELLED: set(),
    SalesOrderStatus.RETURNED: set(),
    SalesOrderStatus.EXPIRED: set(),
}


class OrderStatusTransitionService:
    @staticmethod
    def is_transition_allowed(current, target):
        return target in _ALLOWED_TRANSITIONS.get(current, set())

    @staticmethod
    def validate_transition(current, target):
        if current == target:
            return
        if not OrderStatusTransitionService.is_transition_allowed(current, target):
            raise InvalidStatusTransition(f"Transition from '{current}' to '{target}' is not allowed.")

    @staticmethod
    def get_allowed_transitions(current):
        return tuple(sorted(_ALLOWED_TRANSITIONS.get(current, set())))

    @staticmethod
    def _apply(order, target, *, actor, request=None, before=None, event_code=None, extra_fields=None):
        order.status = target
        if extra_fields:
            for key, value in extra_fields.items():
                setattr(order, key, value)
        order.updated_by_id = actor.user_id if actor else order.updated_by_id
        order.save()
        SalesAudit.record_order(
            order=order,
            actor=actor.user_id if actor else None,
            event_code=event_code or SalesEventType.ORDER_UPDATED,
            before=before,
            request=request,
        )
        return order

    @staticmethod
    def transition(*, order, target, actor, request=None, extra_fields=None, event_code=None):
        if order is None:
            raise OrderNotFound("Sales order is required.")
        OrderStatusTransitionService.validate_transition(order.status, target)
        before = {"status": order.status}
        return OrderStatusTransitionService._apply(order, target, actor=actor, request=request, before=before, event_code=event_code, extra_fields=extra_fields)

    @staticmethod
    def transition_to_draft(*, order, actor, request=None):
        return OrderStatusTransitionService.transition(order=order, target=SalesOrderStatus.DRAFT, actor=actor, request=request, extra_fields={"confirmed_at": None, "approved_at": None, "approved_by": None})

    @staticmethod
    def transition_to_pending_approval(*, order, actor, request=None):
        return OrderStatusTransitionService.transition(order=order, target=SalesOrderStatus.PENDING_APPROVAL, actor=actor, request=request, event_code=SalesEventType.ORDER_SUBMITTED)

    @staticmethod
    def transition_to_approved(*, order, actor, request=None):
        return OrderStatusTransitionService.transition(order=order, target=SalesOrderStatus.APPROVED, actor=actor, request=request, event_code=SalesEventType.ORDER_APPROVED, extra_fields={"approved_by_id": actor.user_id, "approved_at": order.updated_at})

    @staticmethod
    def transition_to_confirmed(*, order, actor, request=None):
        return OrderStatusTransitionService.transition(order=order, target=SalesOrderStatus.CONFIRMED, actor=actor, request=request, event_code=SalesEventType.ORDER_CONFIRMED, extra_fields={"confirmed_at": order.updated_at})

    @staticmethod
    def transition_to_on_hold(*, order, actor, request=None, reason=""):
        return OrderStatusTransitionService.transition(order=order, target=SalesOrderStatus.ON_HOLD, actor=actor, request=request, event_code=SalesEventType.ORDER_ON_HOLD, extra_fields={"hold_reason": reason or ""})

    @staticmethod
    def transition_to_cancelled(*, order, actor, request=None, reason="", reason_code=""):
        return OrderStatusTransitionService.transition(order=order, target=SalesOrderStatus.CANCELLED, actor=actor, request=request, event_code=SalesEventType.ORDER_CANCELLED, extra_fields={"cancelled_at": order.updated_at, "cancellation_reason": reason or "", "cancellation_reason_code": reason_code or ""})