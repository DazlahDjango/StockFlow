# apps/sales/services/return/return_request.py

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import (
    SALES_DEFAULT_RETURN_WINDOW_DAYS,
    ReturnDisposition,
    ReturnReason,
    ReturnStatus,
    SalesEventType,
    SalesOrderLineStatus,
    SalesOrderStatus,
)
from apps.sales.exceptions import (
    InsufficientReturnableQuantity,
    ReturnNotFound,
    ReturnWindowExpired,
    SalesValidationError,
)
from apps.sales.models import Customer, ReturnOrder, ReturnOrderLine, SalesOrder
from apps.sales.services.order.order_sequence import OrderSequenceService
from .return_reason import ReturnReasonService
from apps.sales.services.sales_audit.sales_audit import SalesAudit
from apps.sales.validators import validate_quantity

__all__ = ["ReturnRequestService"]


class ReturnRequestService:
    @staticmethod
    def _resolve_order(*, actor, order_id):
        order = SalesOrder.objects.for_tenant(actor.tenant_id).active().filter(pk=order_id).first()
        if order is None:
            raise ReturnNotFound("Sales order not found for return.")
        SalesAssertions.assert_order_in_tenant(actor, order)
        return order

    @staticmethod
    def _resolve_dispatch(*, actor, dispatch_id):
        if not dispatch_id:
            return None
        from apps.sales.models import Dispatch
        dispatch = Dispatch.objects.for_tenant(actor.tenant_id).active().filter(pk=dispatch_id).first()
        if dispatch is None:
            raise SalesValidationError("Dispatch not found for return.")
        SalesAssertions.assert_dispatch_in_tenant(actor, dispatch)
        return dispatch

    @staticmethod
    def _resolve_window(actor):
        from apps.sales.services.reservation.reservation_policy import ReservationPolicyService
        value = ReservationPolicyService.get_policy_value(actor, "return_window_days", default=SALES_DEFAULT_RETURN_WINDOW_DAYS)
        try:
            return int(value)
        except (TypeError, ValueError):
            return SALES_DEFAULT_RETURN_WINDOW_DAYS

    @staticmethod
    def _validate_lines(*, order, raw_lines, max_returnable_per_order_line):
        if not raw_lines:
            raise SalesValidationError("At least one return line is required.")
        validated = []
        for index, raw in enumerate(raw_lines):
            order_line_id = raw.get("order_line_id")
            if order_line_id is None:
                raise SalesValidationError(f"Line {index + 1}: order_line_id is required.")
            order_line = order.lines.active().filter(pk=order_line_id).first()
            if order_line is None:
                raise SalesValidationError(f"Line {index + 1}: order line not found on the order.")
            quantity = validate_quantity(raw.get("quantity"), allow_zero=False)
            returnable = max_returnable_per_order_line.get(order_line.pk, Decimal("0"))
            if quantity > returnable:
                raise InsufficientReturnableQuantity(
                    f"Line {index + 1}: requested return quantity exceeds the returnable amount.",
                    details={"order_line_id": str(order_line.pk), "requested": str(quantity), "returnable": str(returnable)},
                )
            if order_line.status not in {SalesOrderLineStatus.DISPATCHED, SalesOrderLineStatus.RETURNED}:
                raise SalesValidationError(f"Line {index + 1}: order line is not dispatched, cannot be returned.")
            validated.append({
                "order_line": order_line,
                "position": index,
                "product_id": order_line.product_id,
                "product_variant_id": order_line.product_variant_id if order_line.product_variant else None,
                "sku": order_line.sku,
                "product_name": order_line.product_name,
                "warehouse_id": order_line.warehouse_id or order.warehouse_id,
                "quantity": quantity,
                "unit_price": order_line.unit_price or Decimal("0"),
                "restock_fee": raw.get("restock_fee") or Decimal("0"),
                "notes": raw.get("notes", ""),
                "metadata": raw.get("metadata") or {},
            })
        return validated

    @staticmethod
    def _compute_returnable_per_line(*, order, exclude_return_id=None):
        from django.db.models import Sum
        counts = {}
        qs = ReturnOrderLine.objects.for_tenant(order.tenant_id).active().filter(order_line__order=order)
        if exclude_return_id is not None:
            qs = qs.exclude(return_order_id=exclude_return_id)
        qs = qs.exclude(return_order__status__in=[ReturnStatus.REJECTED, ReturnStatus.CANCELLED])
        rows = qs.values("order_line_id").annotate(total=Sum("quantity_returned"))
        for row in rows:
            counts[row["order_line_id"]] = row["total"] or Decimal("0")
        result = {}
        for line in order.lines.active():
            returned = counts.get(line.pk, Decimal("0"))
            result[line.pk] = max((line.quantity_dispatched or Decimal("0")) - returned, Decimal("0"))
        return result

    @staticmethod
    @transaction.atomic
    def request_return(*, actor, order_id, lines, request=None, dispatch_id=None, warehouse_id=None, reason=None, reason_details="", notes=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_REQUEST)
        order = ReturnRequestService._resolve_order(actor=actor, order_id=order_id)
        SalesAssertions.assert_return_requestable(order.status)
        if not reason or not ReturnReasonService.is_valid_reason(reason):
            raise SalesValidationError("A valid return reason is required.")
        if reason == ReturnReason.OTHER and not reason_details:
            raise SalesValidationError("Detailed reason is required for 'other'.")
        dispatch = ReturnRequestService._resolve_dispatch(actor=actor, dispatch_id=dispatch_id)
        if dispatch is not None and dispatch.order_id != order.pk:
            raise SalesValidationError("Dispatch does not belong to the target order.")
        if dispatch is not None and dispatch.dispatched_at is None:
            raise SalesValidationError("Dispatch has not been shipped yet.")
        window_days = ReturnRequestService._resolve_window(actor)
        if dispatch is not None:
            SalesAssertions.assert_return_within_window(dispatch=dispatch, window_days=window_days)
        returnable = ReturnRequestService._compute_returnable_per_line(order=order)
        validated_lines = ReturnRequestService._validate_lines(order=order, raw_lines=lines, max_returnable_per_order_line=returnable)
        customer = None
        if order.customer_id is not None:
            customer = Customer.objects.for_tenant(actor.tenant_id).active().filter(pk=order.customer_id).first()
        return_number = OrderSequenceService.next_return_number(tenant=actor.tenant_id)
        resolved_warehouse_id = warehouse_id or (dispatch.warehouse_id if dispatch else None) or order.warehouse_id
        record = ReturnOrder.objects.create(
            tenant_id=actor.tenant_id,
            return_number=return_number,
            order=order,
            dispatch=dispatch,
            customer=customer,
            warehouse_id=resolved_warehouse_id,
            status=ReturnStatus.REQUESTED,
            reason=reason,
            reason_details=reason_details or "",
            requested_at=timezone.now(),
            requested_by_id=actor.user_id,
            notes=notes or "",
            created_by_id=actor.user_id,
            updated_by_id=actor.user_id,
        )
        total_quantity = Decimal("0")
        total_refund = Decimal("0")
        for payload in validated_lines:
            line = ReturnOrderLine.objects.create(
                tenant_id=actor.tenant_id,
                return_order=record,
                order_line=payload["order_line"],
                position=payload["position"],
                product_id=payload["product_id"],
                product_variant_id=payload["product_variant_id"],
                sku=payload["sku"],
                product_name=payload["product_name"],
                warehouse_id=payload["warehouse_id"],
                disposition=ReturnDisposition.PENDING_INSPECTION,
                quantity_returned=payload["quantity"],
                quantity_processed=Decimal("0"),
                unit_price=payload["unit_price"],
                refund_amount=(payload["quantity"] * payload["unit_price"]).quantize(Decimal("0.01")),
                restock_fee=payload["restock_fee"],
                notes=payload["notes"],
                metadata=payload["metadata"],
                created_by_id=actor.user_id,
                updated_by_id=actor.user_id,
            )
            total_quantity += payload["quantity"]
            total_refund += line.refund_amount
        record.quantity_returned = total_quantity
        record.refund_amount = total_refund
        record.updated_by_id = actor.user_id
        record.save(update_fields=["quantity_returned", "refund_amount", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=record, actor=actor.user_id, event_code=SalesEventType.RETURN_REQUESTED, request=request)
        for line in record.lines.active():
            SalesAudit.record_return_line(return_line=line, actor=actor.user_id, event_code=SalesEventType.RETURN_REQUESTED, request=request)
        return record

    @staticmethod
    @transaction.atomic
    def update_return_lines(*, actor, return_order, lines, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_REQUEST)
        SalesAssertions.assert_return_in_tenant(actor, return_order)
        if return_order.status not in {ReturnStatus.REQUESTED, ReturnStatus.PENDING_APPROVAL}:
            from apps.sales.exceptions import ReturnNotMutable
            raise ReturnNotMutable("Only requested returns can be modified.")
        order = return_order.order
        returnable = ReturnRequestService._compute_returnable_per_line(order=order, exclude_return_id=return_order.pk)
        validated = ReturnRequestService._validate_lines(order=order, raw_lines=lines, max_returnable_per_order_line=returnable)
        return_order.lines.active().update(is_deleted=True, deleted_at=timezone.now(), deleted_by_id=actor.user_id)
        total_quantity = Decimal("0")
        total_refund = Decimal("0")
        for payload in validated:
            line = ReturnOrderLine.objects.create(
                tenant_id=actor.tenant_id,
                return_order=return_order,
                order_line=payload["order_line"],
                position=payload["position"],
                product_id=payload["product_id"],
                product_variant_id=payload["product_variant_id"],
                sku=payload["sku"],
                product_name=payload["product_name"],
                warehouse_id=payload["warehouse_id"],
                disposition=ReturnDisposition.PENDING_INSPECTION,
                quantity_returned=payload["quantity"],
                quantity_processed=Decimal("0"),
                unit_price=payload["unit_price"],
                refund_amount=(payload["quantity"] * payload["unit_price"]).quantize(Decimal("0.01")),
                restock_fee=payload["restock_fee"],
                notes=payload["notes"],
                metadata=payload["metadata"],
                created_by_id=actor.user_id,
                updated_by_id=actor.user_id,
            )
            total_quantity += payload["quantity"]
            total_refund += line.refund_amount
        return_order.quantity_returned = total_quantity
        return_order.refund_amount = total_refund
        return_order.updated_by_id = actor.user_id
        return_order.save(update_fields=["quantity_returned", "refund_amount", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=return_order, actor=actor.user_id, event_code=SalesEventType.RETURN_REQUESTED, metadata={"action": "lines_updated"}, request=request)
        return return_order

    @staticmethod
    @transaction.atomic
    def cancel_return(*, actor, return_order, reason="", request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_REQUEST)
        SalesAssertions.assert_return_in_tenant(actor, return_order)
        if return_order.status in {ReturnStatus.COMPLETED, ReturnStatus.CANCELLED, ReturnStatus.REJECTED, ReturnStatus.WRITTEN_OFF, ReturnStatus.RESTOCKED}:
            from apps.sales.exceptions import ReturnNotMutable
            raise ReturnNotMutable("Return is already terminal.")
        if not reason:
            raise SalesValidationError("A cancellation reason is required.")
        return_order.status = ReturnStatus.CANCELLED
        return_order.notes = (return_order.notes or "") + f"\nCancellation: {reason}"
        return_order.updated_by_id = actor.user_id
        return_order.save(update_fields=["status", "notes", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=return_order, actor=actor.user_id, event_code=SalesEventType.RETURN_REJECTED, metadata={"action": "cancelled", "reason": reason}, request=request)
        return return_order