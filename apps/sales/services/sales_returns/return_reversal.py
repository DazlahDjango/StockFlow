# apps/sales/services/return/return_reversal.py

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.inventory.constants import MovementType
from apps.inventory.services.posting import MovementRequest, ReceiptService
from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import (
    ReturnDisposition,
    ReturnStatus,
    SalesEventType,
    SalesOrderLineStatus,
    SalesOrderStatus,
)
from apps.sales.exceptions import (
    InventoryIntegrationError,
    ReturnDispositionInvalid,
    ReturnNotMutable,
    SalesValidationError,
)
from apps.sales.services.sales_audit.sales_audit import SalesAudit

__all__ = ["ReturnReversalService"]


class ReturnReversalService:
    @staticmethod
    def _resolve_inventory_reference_type():
        from apps.inventory.constants import ReferenceType
        for candidate in ("SALES_RETURN", "RETURN", "SALES_ORDER"):
            if hasattr(ReferenceType, candidate):
                return getattr(ReferenceType, candidate)
        return getattr(ReferenceType, "SALES_ORDER")

    @staticmethod
    def _restock_line(*, actor, return_order, line, request=None):
        if line.product_id is None or line.warehouse_id is None:
            raise SalesValidationError("Return line is missing product or warehouse for restock.")
        try:
            result = ReceiptService.post(MovementRequest(
                tenant=return_order.tenant,
                product=line.product,
                warehouse=line.warehouse,
                movement_type=MovementType.RECEIPT,
                quantity=line.quantity_returned,
                reference_type=ReturnReversalService._resolve_inventory_reference_type(),
                reference_id=str(return_order.pk),
                reason="sales_return_restock",
                note=f"Return {return_order.return_number}",
                occurred_at=None,
                idempotency_key=f"sales-return-restock-{return_order.pk}-{line.pk}",
                actor=actor,
                metadata={"return_id": str(return_order.pk), "return_line_id": str(line.pk)},
            ))
        except Exception as exc:
            raise InventoryIntegrationError("Failed to restock return line.", details={"line_id": str(line.pk), "reason": str(exc)}) from exc
        if result is not None and getattr(result, "movement", None) is not None:
            line.stock_movement = result.movement
        line.quantity_processed = line.quantity_returned
        line.restocked_at = timezone.now()
        line.updated_by_id = actor.user_id
        line.save(update_fields=["stock_movement", "quantity_processed", "restocked_at", "updated_by", "updated_at"])

    @staticmethod
    @transaction.atomic
    def restock(*, actor, return_order, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_RESTOCK)
        SalesAssertions.assert_return_in_tenant(actor, return_order)
        if return_order.status not in {ReturnStatus.RECEIVED, ReturnStatus.INSPECTING}:
            raise ReturnNotMutable("Only received or inspecting returns can be restocked.")
        restockable = return_order.lines.active().filter(disposition=ReturnDisposition.RESTOCK)
        if not restockable.exists():
            raise SalesValidationError("No return lines are marked for restock.")
        for line in restockable:
            ReturnReversalService._restock_line(actor=actor, return_order=return_order, line=line, request=request)
        total_restocked = Decimal("0")
        for line in restockable:
            total_restocked += line.quantity_processed or Decimal("0")
        return_order.quantity_restocked = (return_order.quantity_restocked or Decimal("0")) + total_restocked
        remaining_for_restock = return_order.lines.active().filter(disposition=ReturnDisposition.RESTOCK, quantity_processed=0).count()
        if remaining_for_restock == 0:
            return_order.status = ReturnStatus.RESTOCKED
            return_order.completed_at = timezone.now()
        return_order.updated_by_id = actor.user_id
        return_order.save(update_fields=["quantity_restocked", "status", "completed_at", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=return_order, actor=actor.user_id, event_code=SalesEventType.RETURN_RESTOCKED, metadata={"restocked": str(total_restocked)}, request=request)
        return return_order

    @staticmethod
    @transaction.atomic
    def write_off(*, actor, return_order, request=None, reason=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_WRITE_OFF)
        SalesAssertions.assert_return_in_tenant(actor, return_order)
        if return_order.status not in {ReturnStatus.RECEIVED, ReturnStatus.INSPECTING}:
            raise ReturnNotMutable("Only received or inspecting returns can be written off.")
        write_off_dispositions = {
            ReturnDisposition.SCRAP,
            ReturnDisposition.QUARANTINE,
            ReturnDisposition.RETURN_TO_SUPPLIER,
            ReturnDisposition.REPAIR,
        }
        total = Decimal("0")
        for line in return_order.lines.active().filter(disposition__in=write_off_dispositions):
            line.quantity_processed = line.quantity_returned
            line.updated_by_id = actor.user_id
            line.save(update_fields=["quantity_processed", "updated_by", "updated_at"])
            total += line.quantity_processed or Decimal("0")
        if total == 0:
            raise SalesValidationError("No return lines eligible for write-off.")
        return_order.quantity_written_off = total
        remaining_restock = return_order.lines.active().filter(disposition=ReturnDisposition.RESTOCK, quantity_processed=0).count()
        if remaining_restock == 0:
            return_order.status = ReturnStatus.WRITTEN_OFF
            return_order.completed_at = timezone.now()
        return_order.updated_by_id = actor.user_id
        return_order.save(update_fields=["quantity_written_off", "status", "completed_at", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=return_order, actor=actor.user_id, event_code=SalesEventType.RETURN_WRITTEN_OFF, metadata={"written_off": str(total), "reason": reason or ""}, request=request)
        return return_order

    @staticmethod
    @transaction.atomic
    def reverse_return(*, actor, return_order, reason="", request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_APPROVE)
        SalesAssertions.assert_return_in_tenant(actor, return_order)
        if return_order.status in {ReturnStatus.COMPLETED, ReturnStatus.CANCELLED, ReturnStatus.REJECTED}:
            raise ReturnNotMutable("Return is already terminal.")
        if not reason:
            raise SalesValidationError("A reversal reason is required.")
        for line in return_order.lines.active():
            if line.stock_movement_id is not None:
                try:
                    from apps.inventory.services.posting import ReversalService
                    ReversalService.reverse_movement(
                        movement=line.stock_movement,
                        idempotency_key=f"sales-return-reverse-{return_order.pk}-{line.pk}",
                        actor=actor,
                        note=reason,
                        metadata={"return_id": str(return_order.pk), "return_line_id": str(line.pk)},
                    )
                except Exception as exc:
                    raise InventoryIntegrationError("Failed to reverse return movement.", details={"line_id": str(line.pk), "reason": str(exc)}) from exc
                line.quantity_processed = Decimal("0")
                line.updated_by_id = actor.user_id
                line.save(update_fields=["quantity_processed", "updated_by", "updated_at"])
        return_order.status = ReturnStatus.CANCELLED
        return_order.notes = (return_order.notes or "") + f"\nReversal: {reason}"
        return_order.updated_by_id = actor.user_id
        return_order.save(update_fields=["status", "notes", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=return_order, actor=actor.user_id, event_code=SalesEventType.RETURN_REJECTED, metadata={"action": "reversed", "reason": reason}, request=request)
        return return_order