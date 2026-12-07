# apps/sales/services/fulfilment/dispatch.py

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.inventory.constants import MovementType, ReferenceType as InventoryReferenceType
from apps.inventory.services.posting import IssueService, MovementRequest, ReversalService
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
    DispatchAlreadyCompleted,
    DispatchNotMutable,
    FulfilmentNotMutable,
    InventoryIntegrationError,
    SalesValidationError,
)
from apps.sales.models import Dispatch
from apps.sales.services.order.order_sequence import OrderSequenceService
from apps.sales.services.sales_audit.sales_audit import SalesAudit

__all__ = ["DispatchService"]


def _default_shipped_to(fulfilment):
    order = fulfilment.order if fulfilment else None
    if order is None:
        return {}
    if order.shipping_address:
        return order.shipping_address
    return {}


class DispatchService:
    @staticmethod
    @transaction.atomic
    def create_dispatch(*, actor, fulfilment, request=None, carrier="", tracking_number="", expected_delivery_at=None, shipped_to=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.DISPATCH_CREATE)
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.status != FulfilmentStatus.READY_FOR_DISPATCH:
            raise FulfilmentNotMutable("Fulfilment is not ready for dispatch.")
        if fulfilment.dispatch_id is not None:
            raise SalesValidationError("A dispatch already exists for this fulfilment.")
        dispatch_number = OrderSequenceService.next_dispatch_number(tenant=actor.tenant_id)
        dispatch = Dispatch.objects.create(
            tenant_id=actor.tenant_id,
            dispatch_number=dispatch_number,
            order=fulfilment.order,
            fulfilment=fulfilment,
            customer=fulfilment.order.customer,
            warehouse=fulfilment.warehouse,
            status=DispatchStatus.DRAFT,
            carrier=carrier or "",
            tracking_number=tracking_number or "",
            shipping_method=fulfilment.order.shipping_method,
            quantity_dispatched=fulfilment.quantity_fulfilled,
            expected_delivery_at=expected_delivery_at,
            shipped_from={"warehouse_id": str(fulfilment.warehouse_id) if fulfilment.warehouse_id else None},
            shipped_to=shipped_to or _default_shipped_to(fulfilment),
            created_by_id=actor.user_id,
            updated_by_id=actor.user_id,
        )
        fulfilment.dispatch = dispatch
        fulfilment.updated_by_id = actor.user_id
        fulfilment.save(update_fields=["dispatch", "updated_by", "updated_at"])
        SalesAudit.record_dispatch(dispatch=dispatch, actor=actor.user_id, event_code=SalesEventType.DISPATCH_CREATED, request=request)
        return dispatch

    @staticmethod
    @transaction.atomic
    def mark_ready(*, actor, dispatch, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.DISPATCH_CONFIRM)
        SalesAssertions.assert_dispatch_in_tenant(actor, dispatch)
        if dispatch is None:
            raise DispatchNotMutable("Dispatch is required.")
        if dispatch.status != DispatchStatus.DRAFT:
            raise DispatchNotMutable("Only draft dispatches can be marked ready.")
        dispatch.status = DispatchStatus.READY
        dispatch.updated_by_id = actor.user_id
        dispatch.save(update_fields=["status", "updated_by", "updated_at"])
        SalesAudit.record_dispatch(dispatch=dispatch, actor=actor.user_id, event_code=SalesEventType.DISPATCH_CREATED, metadata={"stage": "ready"}, request=request)
        return dispatch

    @staticmethod
    @transaction.atomic
    def mark_in_transit(*, actor, dispatch, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.DISPATCH_CONFIRM)
        SalesAssertions.assert_dispatch_in_tenant(actor, dispatch)
        if dispatch is None:
            raise DispatchNotMutable("Dispatch is required.")
        if dispatch.status not in {DispatchStatus.READY, DispatchStatus.DRAFT}:
            raise DispatchNotMutable("Dispatch is not ready to be marked in transit.")
        DispatchService._issue_stock(actor=actor, dispatch=dispatch, request=request)
        dispatch.status = DispatchStatus.IN_TRANSIT
        dispatch.dispatched_at = timezone.now()
        dispatch.updated_by_id = actor.user_id
        dispatch.save(update_fields=["status", "dispatched_at", "updated_by", "updated_at"])
        SalesAudit.record_dispatch(dispatch=dispatch, actor=actor.user_id, event_code=SalesEventType.DISPATCH_IN_TRANSIT, request=request)
        return dispatch

    @staticmethod
    @transaction.atomic
    def mark_delivered(*, actor, dispatch, request=None, notes=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.DISPATCH_CONFIRM)
        SalesAssertions.assert_dispatch_in_tenant(actor, dispatch)
        if dispatch is None:
            raise DispatchNotMutable("Dispatch is required.")
        if dispatch.status != DispatchStatus.IN_TRANSIT:
            raise DispatchNotMutable("Only in-transit dispatches can be marked delivered.")
        dispatch.status = DispatchStatus.DELIVERED
        dispatch.delivered_at = timezone.now()
        if notes:
            dispatch.notes = notes
        dispatch.updated_by_id = actor.user_id
        dispatch.save(update_fields=["status", "delivered_at", "notes", "updated_by", "updated_at"])
        SalesAudit.record_dispatch(dispatch=dispatch, actor=actor.user_id, event_code=SalesEventType.DISPATCH_DELIVERED, request=request)
        DispatchService._complete_order_if_eligible(actor=actor, order=dispatch.order, request=request)
        return dispatch

    @staticmethod
    @transaction.atomic
    def mark_failed(*, actor, dispatch, reason="", request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.DISPATCH_CONFIRM)
        SalesAssertions.assert_dispatch_in_tenant(actor, dispatch)
        if dispatch is None:
            raise DispatchNotMutable("Dispatch is required.")
        if dispatch.status in {DispatchStatus.DELIVERED, DispatchStatus.CANCELLED, DispatchStatus.RETURNED}:
            raise DispatchAlreadyCompleted("Dispatch is already terminal.")
        if not reason:
            raise SalesValidationError("A failure reason is required.")
        if dispatch.status == DispatchStatus.IN_TRANSIT:
            DispatchService._reverse_stock(actor=actor, dispatch=dispatch, request=request, note=f"Dispatch failed: {reason}")
        dispatch.status = DispatchStatus.FAILED
        dispatch.failed_at = timezone.now()
        dispatch.notes = reason
        dispatch.updated_by_id = actor.user_id
        dispatch.save(update_fields=["status", "failed_at", "notes", "updated_by", "updated_at"])
        SalesAudit.record_dispatch(dispatch=dispatch, actor=actor.user_id, event_code=SalesEventType.DISPATCH_FAILED, metadata={"reason": reason}, request=request)
        return dispatch

    @staticmethod
    @transaction.atomic
    def cancel_dispatch(*, actor, dispatch, reason="", request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.DISPATCH_CANCEL)
        SalesAssertions.assert_dispatch_in_tenant(actor, dispatch)
        if dispatch is None:
            raise DispatchNotMutable("Dispatch is required.")
        if dispatch.status in {DispatchStatus.DELIVERED, DispatchStatus.CANCELLED, DispatchStatus.RETURNED}:
            raise DispatchAlreadyCompleted("Dispatch is already terminal.")
        if not reason:
            raise SalesValidationError("A cancellation reason is required.")
        if dispatch.status == DispatchStatus.IN_TRANSIT:
            DispatchService._reverse_stock(actor=actor, dispatch=dispatch, request=request, note=f"Dispatch cancelled: {reason}")
        dispatch.status = DispatchStatus.CANCELLED
        dispatch.cancelled_at = timezone.now()
        dispatch.notes = reason
        dispatch.updated_by_id = actor.user_id
        dispatch.save(update_fields=["status", "cancelled_at", "notes", "updated_by", "updated_at"])
        SalesAudit.record_dispatch(dispatch=dispatch, actor=actor.user_id, event_code=SalesEventType.DISPATCH_FAILED, metadata={"cancelled_reason": reason}, request=request)
        return dispatch

    @staticmethod
    def _issue_stock(*, actor, dispatch, request=None):
        if dispatch.fulfilment_id is None:
            return
        fulfilment = dispatch.fulfilment
        order = dispatch.order
        lines = order.lines.active().filter(status__in=[SalesOrderLineStatus.RESERVED, SalesOrderLineStatus.PARTIALLY_RESERVED, SalesOrderLineStatus.PICKED, SalesOrderLineStatus.PACKED])
        for line in lines:
            if line.product_id is None or line.warehouse_id is None:
                continue
            try:
                result = IssueService.post(MovementRequest(
                    tenant=order.tenant,
                    product=line.product,
                    warehouse=line.warehouse,
                    movement_type=MovementType.ISSUE,
                    quantity=line.quantity_fulfilled or line.quantity_ordered,
                    reference_type=InventoryReferenceType.SALES_ORDER,
                    reference_id=str(order.pk),
                    reason="sales_dispatch",
                    note=f"Dispatch {dispatch.dispatch_number}",
                    occurred_at=None,
                    idempotency_key=f"sales-dispatch-{dispatch.pk}-{line.pk}",
                    actor=actor,
                    metadata={"sales_order_id": str(order.pk), "sales_order_line_id": str(line.pk), "dispatch_id": str(dispatch.pk), "fulfilment_id": str(fulfilment.pk)},
                ))
            except Exception as exc:
                raise InventoryIntegrationError("Failed to post stock issue for dispatch.", details={"line_id": str(line.pk), "reason": str(exc)}) from exc
            if result is not None and getattr(result, "movement", None) is not None:
                line.stock_movement = result.movement
            line.quantity_dispatched = (line.quantity_dispatched or Decimal("0")) + (line.quantity_fulfilled or line.quantity_ordered)
            line.status = SalesOrderLineStatus.DISPATCHED
            line.updated_by_id = actor.user_id
            line.save(update_fields=["stock_movement", "quantity_dispatched", "status", "updated_by", "updated_at"])
        SalesAudit.record_dispatch(dispatch=dispatch, actor=actor.user_id, event_code=SalesEventType.STOCK_ISSUED, request=request)

    @staticmethod
    def _reverse_stock(*, actor, dispatch, request=None, note=""):
        order = dispatch.order
        for line in order.lines.active().filter(status=SalesOrderLineStatus.DISPATCHED):
            movement = getattr(line, "stock_movement", None)
            if movement is None:
                continue
            try:
                ReversalService.reverse_movement(
                    movement=movement,
                    idempotency_key=f"sales-dispatch-reverse-{dispatch.pk}-{line.pk}",
                    actor=actor,
                    note=note,
                    metadata={"dispatch_id": str(dispatch.pk), "sales_order_id": str(order.pk), "sales_order_line_id": str(line.pk)},
                )
            except Exception as exc:
                raise InventoryIntegrationError("Failed to reverse stock for dispatch.", details={"line_id": str(line.pk), "reason": str(exc)}) from exc
            line.quantity_dispatched = max((line.quantity_dispatched or Decimal("0")) - (line.quantity_fulfilled or Decimal("0")), Decimal("0"))
            line.status = SalesOrderLineStatus.PARTIALLY_RESERVED
            line.updated_by_id = actor.user_id
            line.save(update_fields=["quantity_dispatched", "status", "updated_by", "updated_at"])
        SalesAudit.record_dispatch(dispatch=dispatch, actor=actor.user_id, event_code=SalesEventType.STOCK_RESTORED, metadata={"note": note}, request=request)

    @staticmethod
    def _complete_order_if_eligible(*, actor, order, request=None):
        if order is None:
            return
        all_dispatched = order.lines.active().exclude(status=SalesOrderLineStatus.DISPATCHED).count() == 0
        if all_dispatched:
            order.status = SalesOrderStatus.COMPLETED
            order.completed_at = timezone.now()
            order.updated_by_id = actor.user_id
            order.save(update_fields=["status", "completed_at", "updated_by", "updated_at"])
            SalesAudit.record_order(order=order, actor=actor.user_id, event_code=SalesEventType.ORDER_CONFIRMED, metadata={"stage": "completed"}, request=request)