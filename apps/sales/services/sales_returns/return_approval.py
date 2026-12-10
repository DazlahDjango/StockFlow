# apps/sales/services/return/return_approval.py

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import (
    ReturnDisposition,
    ReturnStatus,
    SalesEventType,
    SalesOrderLineStatus,
)
from apps.sales.exceptions import (
    ReturnNotApprovable,
    ReturnNotMutable,
    SalesValidationError,
)
from .return_reason import ReturnReasonService
from apps.sales.services.sales_audit.sales_audit import SalesAudit

__all__ = ["ReturnApprovalService"]


class ReturnApprovalService:
    @staticmethod
    @transaction.atomic
    def submit_for_approval(*, actor, return_order, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_REQUEST)
        SalesAssertions.assert_return_in_tenant(actor, return_order)
        if return_order.status != ReturnStatus.REQUESTED:
            raise ReturnNotMutable("Only requested returns can be submitted for approval.")
        return_order.status = ReturnStatus.PENDING_APPROVAL
        return_order.updated_by_id = actor.user_id
        return_order.save(update_fields=["status", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=return_order, actor=actor.user_id, event_code=SalesEventType.RETURN_REQUESTED, metadata={"action": "submitted_for_approval"}, request=request)
        return return_order

    @staticmethod
    @transaction.atomic
    def approve(*, actor, return_order, request=None, notes=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_APPROVE)
        SalesAssertions.assert_return_in_tenant(actor, return_order)
        try:
            SalesAssertions.assert_return_approvable(return_order)
        except Exception as exc:
            raise ReturnNotApprovable(str(exc)) from exc
        if return_order.lines.active().count() == 0:
            raise SalesValidationError("Return has no active lines.")
        return_order.status = ReturnStatus.APPROVED
        return_order.approved_at = timezone.now()
        return_order.approved_by_id = actor.user_id
        if notes:
            return_order.notes = (return_order.notes or "") + f"\nApproval: {notes}"
        return_order.updated_by_id = actor.user_id
        return_order.save(update_fields=["status", "approved_at", "approved_by", "notes", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=return_order, actor=actor.user_id, event_code=SalesEventType.RETURN_APPROVED, metadata={"notes": notes or ""}, request=request)
        return return_order

    @staticmethod
    @transaction.atomic
    def reject(*, actor, return_order, reason="", request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_REJECT)
        SalesAssertions.assert_return_in_tenant(actor, return_order)
        try:
            SalesAssertions.assert_return_approvable(return_order)
        except Exception as exc:
            raise ReturnNotApprovable(str(exc)) from exc
        if not reason:
            raise SalesValidationError("A rejection reason is required.")
        return_order.status = ReturnStatus.REJECTED
        return_order.rejected_at = timezone.now()
        return_order.rejected_by_id = actor.user_id
        return_order.rejection_reason = reason
        return_order.updated_by_id = actor.user_id
        return_order.save(update_fields=["status", "rejected_at", "rejected_by", "rejection_reason", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=return_order, actor=actor.user_id, event_code=SalesEventType.RETURN_REJECTED, metadata={"reason": reason}, request=request)
        return return_order

    @staticmethod
    @transaction.atomic
    def set_line_disposition(*, actor, return_order, line, disposition, request=None, notes=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_APPROVE)
        SalesAssertions.assert_return_line_in_tenant(actor, line)
        SalesAssertions.assert_return_in_tenant(actor, return_order)
        if return_order.status not in {ReturnStatus.APPROVED, ReturnStatus.RECEIVING, ReturnStatus.RECEIVED, ReturnStatus.INSPECTING}:
            raise ReturnNotMutable("Disposition can only be set while return is in an inspectable state.")
        if not ReturnReasonService.is_valid_disposition(disposition):
            raise SalesValidationError("Invalid return disposition.")
        line.disposition = disposition
        if notes:
            line.notes = notes
        line.inspected_at = timezone.now()
        line.inspected_by_id = actor.user_id
        line.updated_by_id = actor.user_id
        line.save(update_fields=["disposition", "notes", "inspected_at", "inspected_by", "updated_by", "updated_at"])
        SalesAudit.record_return_line(return_line=line, actor=actor.user_id, event_code=SalesEventType.RETURN_APPROVED, metadata={"action": "disposition_set", "disposition": disposition}, request=request)
        return line

    @staticmethod
    @transaction.atomic
    def set_bulk_disposition(*, actor, return_order, dispositions, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_APPROVE)
        SalesAssertions.assert_return_in_tenant(actor, return_order)
        if not isinstance(dispositions, dict) or not dispositions:
            raise SalesValidationError("Dispositions payload is required.")
        for line_id, disposition in dispositions.items():
            line = return_order.lines.active().filter(pk=line_id).first()
            if line is None:
                raise SalesValidationError(f"Return line {line_id} not found.")
            ReturnApprovalService.set_line_disposition(actor=actor, return_order=return_order, line=line, disposition=disposition, request=request)
        return return_order

    @staticmethod
    def compute_refund_breakdown(return_order):
        restock_fee_total = Decimal("0")
        refundable_total = Decimal("0")
        for line in return_order.lines.active():
            quantity = line.quantity_returned or Decimal("0")
            unit_price = line.unit_price or Decimal("0")
            restock_fee = line.restock_fee or Decimal("0")
            refundable = (quantity * unit_price) - restock_fee
            if refundable < 0:
                refundable = Decimal("0")
            restock_fee_total += restock_fee
            refundable_total += refundable
        return {
            "restock_fee_total": restock_fee_total,
            "refundable_total": refundable_total,
            "line_count": return_order.lines.active().count(),
        }