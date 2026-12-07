# apps/sales/services/order/order_cancellation.py

from django.db import transaction
from django.utils import timezone

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import (
    CancellationReason,
    CancellationStatus,
    ReservationStatus,
    SalesEventType,
    SalesOrderStatus,
)
from apps.sales.exceptions import (
    CancellationAlreadyResolved,
    OrderNotCancellable,
    OrderNotFound,
    SalesValidationError,
)
from apps.sales.models import Cancellation
from apps.sales.services.order.order_status_transition import OrderStatusTransitionService
from apps.sales.services.sales_audit.sales_audit import SalesAudit

__all__ = ["OrderCancellationService"]


class OrderCancellationService:
    @staticmethod
    def _release_reservations(*, actor, order, request=None):
        from apps.sales.models import Reservation
        from apps.sales.services.reservation.reservation_release import ReservationReleaseService

        active = Reservation.objects.for_tenant(actor.tenant_id).filter(order=order, status__in=[ReservationStatus.ACTIVE, ReservationStatus.PARTIALLY_CONSUMED]).active()
        for reservation in active:
            ReservationReleaseService.release_reservation(actor=actor, reservation=reservation, request=request, reason="order_cancelled")

    @staticmethod
    @transaction.atomic
    def request_cancellation(*, actor, order, reason=None, reason_details="", request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_CANCEL)
        SalesAssertions.assert_order_in_tenant(actor, order)
        if order is None:
            raise OrderNotFound("Sales order is required.")
        try:
            SalesAssertions.assert_order_cancellable(order)
        except Exception as exc:
            raise OrderNotCancellable(str(exc)) from exc
        if not reason:
            raise SalesValidationError("A cancellation reason is required.")
        if reason == CancellationReason.OTHER and not reason_details:
            raise SalesValidationError("Detailed reason is required for 'other'.")
        cancellation = Cancellation.objects.create(
            tenant_id=actor.tenant_id,
            order=order,
            status=CancellationStatus.REQUESTED,
            reason=reason,
            reason_details=reason_details or "",
            requested_by_id=actor.user_id,
            requested_at=timezone.now(),
            release_reservations=True,
            created_by_id=actor.user_id,
            updated_by_id=actor.user_id,
        )
        SalesAudit.record_cancellation(cancellation=cancellation, actor=actor.user_id, event_code=SalesEventType.ORDER_CANCELLED, request=request)
        return cancellation

    @staticmethod
    @transaction.atomic
    def approve_cancellation(*, actor, cancellation, request=None, notes=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_CANCEL)
        SalesAssertions.assert_cancellation_in_tenant(actor, cancellation)
        if cancellation.status != CancellationStatus.REQUESTED:
            raise CancellationAlreadyResolved("Cancellation is already resolved.")
        order = cancellation.order
        SalesAssertions.assert_order_in_tenant(actor, order)
        if order.status in {SalesOrderStatus.CANCELLED, SalesOrderStatus.COMPLETED, SalesOrderStatus.RETURNED}:
            raise OrderNotCancellable("Order is not cancellable in its current status.")

        cancellation.status = CancellationStatus.APPROVED
        cancellation.approved_by_id = actor.user_id
        cancellation.approved_at = timezone.now()
        cancellation.updated_by_id = actor.user_id
        cancellation.save(update_fields=["status", "approved_by", "approved_at", "updated_by", "updated_at"])

        if cancellation.release_reservations:
            OrderCancellationService._release_reservations(actor=actor, order=order, request=request)

        OrderStatusTransitionService.transition_to_cancelled(
            order=order,
            actor=actor,
            request=request,
            reason=cancellation.reason_details or cancellation.get_reason_display(),
            reason_code=cancellation.reason,
        )
        cancellation.status = CancellationStatus.COMPLETED
        cancellation.completed_at = timezone.now()
        cancellation.save(update_fields=["status", "completed_at", "updated_at"])
        SalesAudit.record_cancellation(cancellation=cancellation, actor=actor.user_id, event_code=SalesEventType.ORDER_CANCELLED, metadata={"notes": notes or ""}, request=request)
        SalesAudit.record_order(order=order, actor=actor.user_id, event_code=SalesEventType.ORDER_CANCELLED, request=request)
        return cancellation

    @staticmethod
    @transaction.atomic
    def reject_cancellation(*, actor, cancellation, reason="", request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_CANCEL)
        SalesAssertions.assert_cancellation_in_tenant(actor, cancellation)
        if cancellation.status != CancellationStatus.REQUESTED:
            raise CancellationAlreadyResolved("Cancellation is already resolved.")
        if not reason:
            raise SalesValidationError("A rejection reason is required.")
        cancellation.status = CancellationStatus.REJECTED
        cancellation.rejected_by_id = actor.user_id
        cancellation.rejected_at = timezone.now()
        cancellation.rejection_reason = reason
        cancellation.updated_by_id = actor.user_id
        cancellation.save(update_fields=["status", "rejected_by", "rejected_at", "rejection_reason", "updated_by", "updated_at"])
        SalesAudit.record_cancellation(cancellation=cancellation, actor=actor.user_id, event_code=SalesEventType.ORDER_UPDATED, metadata={"reason": reason}, request=request)
        return cancellation

    @staticmethod
    @transaction.atomic
    def cancel_direct(*, actor, order, reason=None, reason_details="", request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_CANCEL)
        SalesAssertions.assert_order_in_tenant(actor, order)
        if order is None:
            raise OrderNotFound("Sales order is required.")
        try:
            SalesAssertions.assert_order_cancellable(order)
        except Exception as exc:
            raise OrderNotCancellable(str(exc)) from exc
        if not reason:
            raise SalesValidationError("A cancellation reason is required.")
        if reason == CancellationReason.OTHER and not reason_details:
            raise SalesValidationError("Detailed reason is required for 'other'.")
        OrderCancellationService._release_reservations(actor=actor, order=order, request=request)
        OrderStatusTransitionService.transition_to_cancelled(
            order=order,
            actor=actor,
            request=request,
            reason=reason_details or str(reason),
            reason_code=str(reason),
        )
        SalesAudit.record_order(order=order, actor=actor.user_id, event_code=SalesEventType.ORDER_CANCELLED, metadata={"reason": reason, "reason_details": reason_details or ""}, request=request)
        return order