# apps/sales/services/order/order_approval.py

from django.db import transaction
from django.utils import timezone

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import (
    ApprovalAction,
    ApprovalStatus,
    SalesEventType,
    SalesOrderStatus,
)
from apps.sales.exceptions import (
    OrderApprovalRejected,
    OrderNotFound,
    SalesValidationError,
)
from apps.sales.services.order.order_confirmation import OrderConfirmationService
from apps.sales.services.order.order_status_transition import OrderStatusTransitionService
from apps.sales.services.sales_audit.sales_audit import SalesAudit

__all__ = ["OrderApprovalService"]


class OrderApprovalService:
    @staticmethod
    @transaction.atomic
    def submit_for_approval(*, actor, order, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_SUBMIT)
        SalesAssertions.assert_order_in_tenant(actor, order)
        if order is None:
            raise OrderNotFound("Sales order is required.")
        if order.status not in {SalesOrderStatus.DRAFT}:
            raise SalesValidationError("Only draft orders may be submitted for approval.")
        if order.lines.active().count() == 0:
            raise SalesValidationError("Order has no active lines.")
        order.approval_status = ApprovalStatus.PENDING
        order.save(update_fields=["approval_status", "updated_at"])
        OrderStatusTransitionService.transition_to_pending_approval(order=order, actor=actor, request=request)
        SalesAudit.record_order(order=order, actor=actor.user_id, event_code=SalesEventType.ORDER_SUBMITTED, metadata={"approval_action": ApprovalAction.SUBMIT}, request=request)
        return order

    @staticmethod
    @transaction.atomic
    def approve(*, actor, order, request=None, notes=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_APPROVE)
        SalesAssertions.assert_order_in_tenant(actor, order)
        if order is None:
            raise OrderNotFound("Sales order is required.")
        if order.status != SalesOrderStatus.PENDING_APPROVAL:
            raise SalesValidationError("Only orders pending approval can be approved.")
        order.approval_status = ApprovalStatus.APPROVED
        order.approved_by_id = actor.user_id
        order.approved_at = timezone.now()
        order.save(update_fields=["approval_status", "approved_by", "approved_at", "updated_at"])
        OrderStatusTransitionService.transition_to_approved(order=order, actor=actor, request=request)
        SalesAudit.record_order(
            order=order,
            actor=actor.user_id,
            event_code=SalesEventType.ORDER_APPROVED,
            metadata={"approval_action": ApprovalAction.APPROVE, "notes": notes or ""},
            request=request,
        )
        OrderConfirmationService.auto_confirm_after_approval(actor=actor, order=order, request=request)
        return order

    @staticmethod
    def reject(*, actor, order, request=None, reason=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_REJECT)
        SalesAssertions.assert_order_in_tenant(actor, order)
        if order is None:
            raise OrderNotFound("Sales order is required.")
        if order.status != SalesOrderStatus.PENDING_APPROVAL:
            raise SalesValidationError("Only orders pending approval can be rejected.")
        if not reason:
            raise SalesValidationError("A rejection reason is required.")
        with transaction.atomic():
            order.approval_status = ApprovalStatus.REJECTED
            order.save(update_fields=["approval_status", "updated_at"])
            OrderStatusTransitionService.transition_to_draft(order=order, actor=actor, request=request)
            SalesAudit.record_order(
                order=order,
                actor=actor.user_id,
                event_code=SalesEventType.ORDER_REJECTED,
                metadata={"approval_action": ApprovalAction.REJECT, "reason": reason},
                request=request,
            )
        raise OrderApprovalRejected("Order approval was rejected.", details={"order_id": str(order.pk)})

    @staticmethod
    @transaction.atomic
    def escalate(*, actor, order, request=None, reason=""):
        SalesAssertions.assert_order_in_tenant(actor, order)
        if order is None:
            raise OrderNotFound("Sales order is required.")
        if order.status != SalesOrderStatus.PENDING_APPROVAL:
            raise SalesValidationError("Only orders pending approval can be escalated.")
        order.approval_status = ApprovalStatus.ESCALATED
        order.save(update_fields=["approval_status", "updated_at"])
        SalesAudit.record_order(
            order=order,
            actor=actor.user_id,
            event_code=SalesEventType.ORDER_SUBMITTED,
            metadata={"approval_action": ApprovalAction.ESCALATE, "reason": reason or ""},
            request=request,
        )
        return order

    @staticmethod
    @transaction.atomic
    def withdraw(*, actor, order, request=None, reason=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_SUBMIT)
        SalesAssertions.assert_order_in_tenant(actor, order)
        if order is None:
            raise OrderNotFound("Sales order is required.")
        if order.status != SalesOrderStatus.PENDING_APPROVAL:
            raise SalesValidationError("Only orders pending approval can be withdrawn.")
        order.approval_status = ApprovalStatus.NOT_REQUIRED
        order.save(update_fields=["approval_status", "updated_at"])
        OrderStatusTransitionService.transition_to_draft(order=order, actor=actor, request=request)
        SalesAudit.record_order(
            order=order,
            actor=actor.user_id,
            event_code=SalesEventType.ORDER_UPDATED,
            metadata={"approval_action": ApprovalAction.WITHDRAW, "reason": reason or ""},
            request=request,
        )
        return order