# apps/sales/services/order/order_confirmation.py

from decimal import Decimal

from django.db import transaction

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import (
    ApprovalStatus,
    ReservationPolicy,
    SalesConfigKey,
    SalesEventType,
    SalesOrderStatus,
)
from apps.sales.exceptions import (
    CustomerBlacklisted,
    CustomerCreditExceeded,
    OrderApprovalRequired,
    OrderNotFound,
    SalesConflict,
    SalesValidationError,
)
from apps.sales.models import SalesOrder
from apps.sales.services.availability.availability_checker import AvailabilityChecker
from apps.sales.services.order.order_status_transition import OrderStatusTransitionService
from apps.sales.services.reservation.reservation_creation import ReservationCreationService
from apps.sales.services.reservation.reservation_policy import ReservationPolicyService
from apps.sales.services.sales_audit.sales_audit import SalesAudit

__all__ = ["OrderConfirmationService"]


def _resolve_policy_value(actor, key, default=None):
    snapshot = getattr(actor, "sales_policy_snapshot", None) or {}
    raw = snapshot.get(key)
    if isinstance(raw, dict):
        raw = raw.get("value")
    return raw if raw is not None else default


class OrderConfirmationService:
    @staticmethod
    def _needs_approval(*, actor, order):
        threshold = _resolve_policy_value(actor, SalesConfigKey.APPROVAL_THRESHOLD, default=None)
        required = _resolve_policy_value(actor, SalesConfigKey.APPROVAL_REQUIRED, default=False)
        if bool(required):
            return True
        if threshold is not None:
            try:
                return Decimal(str(order.total_amount)) >= Decimal(str(threshold))
            except Exception:
                return False
        return False

    @staticmethod
    def _validate_stock(*, actor, order):
        if order.warehouse_id is None:
            return
        checker = AvailabilityChecker(actor=actor)
        for line in order.lines.active().ordered_by_position():
            result = checker.check_line(line)
            if not result["available"] and result["shortfall"] > 0:
                allow_backorder = bool(_resolve_policy_value(actor, SalesConfigKey.ALLOW_BACKORDER, default=False))
                if not allow_backorder:
                    raise SalesConflict(
                        f"Insufficient availability for SKU '{line.sku}'.",
                        details={"line_id": str(line.pk), "requested": str(line.quantity_ordered), "available": str(result["available_quantity"]), "shortfall": str(result["shortfall"])},
                    )

    @staticmethod
    @transaction.atomic
    def confirm(*, actor, order, request=None, skip_availability=False):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_CONFIRM)
        SalesAssertions.assert_order_in_tenant(actor, order)
        if order is None:
            raise OrderNotFound("Sales order is required.")
        if order.status not in {SalesOrderStatus.DRAFT, SalesOrderStatus.APPROVED}:
            SalesAssertions.assert_order_mutable(order)
        if order.customer_id is not None:
            if order.customer.status == "blacklisted":
                raise CustomerBlacklisted("Customer is blacklisted.")
            credit_limit = Decimal(str(order.customer.credit_limit or 0))
            credit_used = Decimal(str(order.customer.credit_used or 0))
            if credit_limit > 0 and (credit_used + Decimal(str(order.total_amount))) > credit_limit:
                raise CustomerCreditExceeded("Customer credit limit would be exceeded by this order.")
        if not skip_availability:
            OrderConfirmationService._validate_stock(actor=actor, order=order)

        if order.status == SalesOrderStatus.DRAFT and OrderConfirmationService._needs_approval(actor=actor, order=order):
            order.approval_status = ApprovalStatus.PENDING
            order.save(update_fields=["approval_status", "updated_at"])
            OrderStatusTransitionService.transition_to_pending_approval(order=order, actor=actor, request=request)
            raise OrderApprovalRequired("Order requires approval before confirmation.")

        before = {"status": order.status}
        confirmed_order = OrderStatusTransitionService.transition_to_confirmed(order=order, actor=actor, request=request)
        SalesAudit.record_order(order=confirmed_order, actor=actor.user_id, event_code=SalesEventType.ORDER_CONFIRMED, before=before, request=request)
        if (
            not skip_availability
            and ReservationPolicyService.get_policy_for_order(actor, confirmed_order) == ReservationPolicy.ON_CONFIRM
        ):
            ReservationCreationService.reserve_on_policy(
                actor=actor,
                order=confirmed_order,
                request=request,
            )
        return confirmed_order

    @staticmethod
    @transaction.atomic
    def auto_confirm_after_approval(*, actor, order, request=None):
        auto_confirm = bool(_resolve_policy_value(actor, SalesConfigKey.AUTO_CONFIRM, default=False))
        if not auto_confirm:
            return order
        return OrderConfirmationService.confirm(actor=actor, order=order, request=request)

    @staticmethod
    @transaction.atomic
    def validate_confirmation_readiness(*, actor, order):
        SalesAssertions.assert_order_in_tenant(actor, order)
        if order.lines.active().count() == 0:
            raise SalesValidationError("Order has no active lines.")
        if order.total_amount < 0:
            raise SalesValidationError("Order total cannot be negative.")
        if order.balance_due < 0:
            raise SalesValidationError("Order balance cannot be negative.")
        return True