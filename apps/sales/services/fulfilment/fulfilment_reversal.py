# apps/sales/services/fulfilment/fulfilment_reversal.py

from decimal import Decimal

from django.db import transaction

from apps.inventory.services.posting import ReversalService
from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import (
    DispatchStatus,
    FulfilmentStatus,
    SalesEventType,
    SalesOrderLineStatus,
    SalesOrderStatus,
)
from apps.sales.exceptions import (
    FulfilmentAlreadyCompleted,
    FulfilmentNotMutable,
    InventoryIntegrationError,
    SalesValidationError,
)
from apps.sales.services.sales_audit.sales_audit import SalesAudit

__all__ = ["FulfilmentReversalService"]


class FulfilmentReversalService:
    @staticmethod
    @transaction.atomic
    def cancel_fulfilment(*, actor, fulfilment, reason="", request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_VIEW)
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.status in {FulfilmentStatus.DISPATCHED, FulfilmentStatus.CANCELLED, FulfilmentStatus.FAILED}:
            raise FulfilmentAlreadyCompleted("Fulfilment is already terminal.")
        if fulfilment.dispatch_id is not None and fulfilment.dispatch.status in {DispatchStatus.IN_TRANSIT, DispatchStatus.DELIVERED}:
            raise SalesValidationError("Cannot cancel a fulfilment whose dispatch is already shipped or delivered.")
        if not reason:
            raise SalesValidationError("A cancellation reason is required.")
        fulfilment.status = FulfilmentStatus.CANCELLED
        fulfilment.notes = reason
        fulfilment.updated_by_id = actor.user_id
        fulfilment.save(update_fields=["status", "notes", "updated_by", "updated_at"])
        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.FULFILMENT_PICKED, metadata={"cancelled_reason": reason}, request=request)
        return fulfilment

    @staticmethod
    @transaction.atomic
    def fail_fulfilment(*, actor, fulfilment, reason="", request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_VIEW)
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.status in {FulfilmentStatus.DISPATCHED, FulfilmentStatus.CANCELLED, FulfilmentStatus.FAILED}:
            raise FulfilmentAlreadyCompleted("Fulfilment is already terminal.")
        if not reason:
            raise SalesValidationError("A failure reason is required.")
        fulfilment.status = FulfilmentStatus.FAILED
        fulfilment.notes = reason
        fulfilment.updated_by_id = actor.user_id
        fulfilment.save(update_fields=["status", "notes", "updated_by", "updated_at"])
        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.FULFILMENT_PICKED, metadata={"failed_reason": reason}, request=request)
        return fulfilment

    @staticmethod
    @transaction.atomic
    def reverse_fulfilment(*, actor, fulfilment, reason="", request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_VIEW)
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.status != FulfilmentStatus.DISPATCHED:
            raise FulfilmentNotMutable("Only dispatched fulfilments can be reversed.")
        if not reason:
            raise SalesValidationError("A reversal reason is required.")
        dispatch = fulfilment.dispatch
        if dispatch is not None and dispatch.status == DispatchStatus.DELIVERED:
            raise SalesValidationError("Delivered dispatches require a return, not a reversal.")

        order = fulfilment.order
        reversed_lines = order.lines.active().filter(status=SalesOrderLineStatus.DISPATCHED)
        for line in reversed_lines:
            movement = getattr(line, "stock_movement", None)
            if movement is not None:
                try:
                    ReversalService.reverse_movement(
                        movement=movement,
                        idempotency_key=f"sales-fulfilment-reverse-{fulfilment.pk}-{line.pk}",
                        actor=actor,
                        note=reason,
                        metadata={"fulfilment_id": str(fulfilment.pk), "sales_order_id": str(order.pk), "sales_order_line_id": str(line.pk)},
                    )
                except Exception as exc:
                    raise InventoryIntegrationError("Failed to reverse stock for fulfilment.", details={"line_id": str(line.pk), "reason": str(exc)}) from exc
            line.quantity_dispatched = max((line.quantity_dispatched or Decimal("0")) - (line.quantity_fulfilled or Decimal("0")), Decimal("0"))
            line.status = SalesOrderLineStatus.PARTIALLY_RESERVED
            line.updated_by_id = actor.user_id
            line.save(update_fields=["quantity_dispatched", "status", "updated_by", "updated_at"])

        fulfilment.status = FulfilmentStatus.CANCELLED
        fulfilment.notes = f"Reversal: {reason}"
        fulfilment.updated_by_id = actor.user_id
        fulfilment.save(update_fields=["status", "notes", "updated_by", "updated_at"])

        if order.status in {SalesOrderStatus.DISPATCHED, SalesOrderStatus.COMPLETED}:
            order.status = SalesOrderStatus.CONFIRMED
            order.updated_by_id = actor.user_id
            order.save(update_fields=["status", "updated_by", "updated_at"])

        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.STOCK_RESTORED, metadata={"reversal_reason": reason}, request=request)
        return fulfilment

    @staticmethod
    @transaction.atomic
    def reopen_fulfilment(*, actor, fulfilment, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_VIEW)
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.status not in {FulfilmentStatus.FAILED, FulfilmentStatus.CANCELLED}:
            raise FulfilmentNotMutable("Only failed or cancelled fulfilments can be reopened.")
        fulfilment.status = FulfilmentStatus.PENDING
        fulfilment.quantity_fulfilled = Decimal("0")
        fulfilment.updated_by_id = actor.user_id
        fulfilment.save(update_fields=["status", "quantity_fulfilled", "updated_by", "updated_at"])
        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.FULFILMENT_STARTED, metadata={"stage": "reopened"}, request=request)
        return fulfilment