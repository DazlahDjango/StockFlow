# apps/sales/services/return/return_receipt.py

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
    ReturnNotMutable,
    SalesValidationError,
)
from .return_reason import ReturnReasonService
from apps.sales.services.sales_audit.sales_audit import SalesAudit
from apps.sales.validators import validate_quantity

__all__ = ["ReturnReceiptService"]


class ReturnReceiptService:
    @staticmethod
    @transaction.atomic
    def receive(*, actor, return_order, request=None, notes=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_RECEIVE)
        SalesAssertions.assert_return_in_tenant(actor, return_order)
        if return_order.status != ReturnStatus.APPROVED:
            raise ReturnNotMutable("Only approved returns can be received.")
        if return_order.lines.active().count() == 0:
            raise SalesValidationError("Return has no active lines.")
        return_order.status = ReturnStatus.RECEIVED
        return_order.received_at = timezone.now()
        if notes:
            return_order.notes = (return_order.notes or "") + f"\nReceipt: {notes}"
        return_order.updated_by_id = actor.user_id
        return_order.save(update_fields=["status", "received_at", "notes", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=return_order, actor=actor.user_id, event_code=SalesEventType.RETURN_RECEIVED, request=request)
        return return_order

    @staticmethod
    @transaction.atomic
    def record_line_received(*, actor, return_order, line, received_quantity, request=None, notes=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_RECEIVE)
        SalesAssertions.assert_return_line_in_tenant(actor, line)
        SalesAssertions.assert_return_in_tenant(actor, return_order)
        if return_order.status not in {ReturnStatus.APPROVED, ReturnStatus.RECEIVING, ReturnStatus.RECEIVED, ReturnStatus.INSPECTING}:
            raise ReturnNotMutable("Return is not in a receivable state.")
        quantity = validate_quantity(received_quantity, allow_zero=True)
        if quantity > line.quantity_returned:
            raise SalesValidationError("Received quantity exceeds the requested return quantity.")
        line.quantity_processed = quantity
        if notes:
            line.notes = notes
        line.updated_by_id = actor.user_id
        line.save(update_fields=["quantity_processed", "notes", "updated_by", "updated_at"])
        SalesAudit.record_return_line(return_line=line, actor=actor.user_id, event_code=SalesEventType.RETURN_RECEIVED, metadata={"received_quantity": str(quantity)}, request=request)
        return line

    @staticmethod
    @transaction.atomic
    def complete_inspection(*, actor, return_order, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_RECEIVE)
        SalesAssertions.assert_return_in_tenant(actor, return_order)
        if return_order.status not in {ReturnStatus.RECEIVED, ReturnStatus.INSPECTING}:
            raise ReturnNotMutable("Only received returns can finish inspection.")
        pending = return_order.lines.active().filter(disposition=ReturnDisposition.PENDING_INSPECTION).count()
        if pending > 0:
            raise SalesValidationError(f"{pending} line(s) still pending inspection disposition.")
        return_order.status = ReturnStatus.INSPECTING
        return_order.updated_by_id = actor.user_id
        return_order.save(update_fields=["status", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=return_order, actor=actor.user_id, event_code=SalesEventType.RETURN_RECEIVED, metadata={"action": "inspection_completed"}, request=request)
        return return_order

    @staticmethod
    @transaction.atomic
    def mark_received_if_all_processed(*, actor, return_order, request=None):
        total = return_order.lines.active().count()
        processed = return_order.lines.active().filter(quantity_processed__gt=0).count()
        if total > 0 and processed >= total:
            return_order.status = ReturnStatus.INSPECTING
            return_order.updated_by_id = actor.user_id
            return_order.save(update_fields=["status", "updated_by", "updated_at"])
            SalesAudit.record_return(return_order=return_order, actor=actor.user_id, event_code=SalesEventType.RETURN_RECEIVED, metadata={"action": "all_lines_received"}, request=request)
        return return_order