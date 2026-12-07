# apps/sales/services/fulfilment/fulfilment_state.py

from decimal import Decimal

from django.db import transaction

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import (
    FulfilmentStatus,
    ReservationStatus,
    SalesEventType,
    SalesOrderLineStatus,
    SalesOrderStatus,
)
from apps.sales.exceptions import (
    FulfilmentAlreadyCompleted,
    FulfilmentNotMutable,
    OrderNotFulfillable,
    SalesValidationError,
)
from apps.sales.models import Fulfilment
from apps.sales.services.order.order_sequence import OrderSequenceService
from apps.sales.services.sales_audit.sales_audit import SalesAudit

__all__ = ["FulfilmentStateService"]


class FulfilmentStateService:
    @staticmethod
    @transaction.atomic
    def create_fulfilment(*, actor, order, warehouse_id=None, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_VIEW)
        SalesAssertions.assert_order_in_tenant(actor, order)
        if order is None:
            raise OrderNotFulfillable("Order is required.")
        if order.status not in {SalesOrderStatus.CONFIRMED, SalesOrderStatus.PARTIALLY_RESERVED, SalesOrderStatus.RESERVED, SalesOrderStatus.PARTIALLY_FULFILLED}:
            raise OrderNotFulfillable("Order is not in a fulfillable state.")
        required_lines = order.lines.active().filter(status__in=[SalesOrderLineStatus.RESERVED, SalesOrderLineStatus.PARTIALLY_RESERVED])
        if not required_lines.exists():
            raise OrderNotFulfillable("Order has no reservable lines to fulfil.")
        total_required = sum((line.quantity_ordered or Decimal("0")) - (line.quantity_fulfilled or Decimal("0")) for line in required_lines)
        if total_required <= 0:
            raise OrderNotFulfillable("Order has no remaining quantity to fulfil.")
        fulfilment_number = OrderSequenceService.next_number(tenant=actor.tenant_id, key="dispatch")
        fulfilment = Fulfilment.objects.create(
            tenant_id=actor.tenant_id,
            fulfilment_number=fulfilment_number,
            order=order,
            warehouse_id=warehouse_id or order.warehouse_id,
            status=FulfilmentStatus.PENDING,
            quantity_required=total_required,
            quantity_fulfilled=Decimal("0"),
            created_by_id=actor.user_id,
            updated_by_id=actor.user_id,
        )
        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.FULFILMENT_STARTED, request=request)
        return fulfilment

    @staticmethod
    @transaction.atomic
    def transition_status(*, actor, fulfilment, target_status, request=None, extra_fields=None):
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.status in {FulfilmentStatus.DISPATCHED, FulfilmentStatus.CANCELLED, FulfilmentStatus.FAILED}:
            raise FulfilmentAlreadyCompleted("Fulfilment is already terminal.")
        fulfilment.status = target_status
        if target_status == FulfilmentStatus.PICKING and fulfilment.started_at is None:
            from django.utils import timezone
            fulfilment.started_at = timezone.now()
        if target_status == FulfilmentStatus.PICKED:
            from django.utils import timezone
            fulfilment.picked_at = timezone.now()
        if target_status == FulfilmentStatus.PACKED:
            from django.utils import timezone
            fulfilment.packed_at = timezone.now()
        if target_status == FulfilmentStatus.READY_FOR_DISPATCH and fulfilment.quantity_fulfilled < fulfilment.quantity_required:
            raise SalesValidationError("Cannot mark ready for dispatch before full quantity is fulfilled.")
        if extra_fields:
            for key, value in extra_fields.items():
                setattr(fulfilment, key, value)
        fulfilment.updated_by_id = actor.user_id
        fulfilment.save()
        return fulfilment

    @staticmethod
    @transaction.atomic
    def complete_fulfilment(*, actor, fulfilment, request=None):
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        from django.utils import timezone
        fulfilment.status = FulfilmentStatus.DISPATCHED
        fulfilment.dispatched_at = timezone.now()
        fulfilment.completed_at = timezone.now()
        fulfilment.quantity_fulfilled = fulfilment.quantity_required
        fulfilment.updated_by_id = actor.user_id
        fulfilment.save()

        order = fulfilment.order
        for line in order.lines.active():
            if line.status in {SalesOrderLineStatus.RESERVED, SalesOrderLineStatus.PARTIALLY_RESERVED, SalesOrderLineStatus.PICKED, SalesOrderLineStatus.PACKED}:
                line.quantity_fulfilled = line.quantity_ordered
                line.status = SalesOrderLineStatus.DISPATCHED
                line.updated_by_id = actor.user_id
                line.save(update_fields=["quantity_fulfilled", "status", "updated_by", "updated_at"])
        if order.lines.active().filter(status=SalesOrderLineStatus.DISPATCHED).count() == order.lines.active().count():
            order.status = SalesOrderStatus.DISPATCHED
            order.fulfilled_at = timezone.now()
            order.dispatched_at = timezone.now()
            order.updated_by_id = actor.user_id
            order.save(update_fields=["status", "fulfilled_at", "dispatched_at", "updated_by", "updated_at"])
        else:
            order.status = SalesOrderStatus.PARTIALLY_FULFILLED
            order.updated_by_id = actor.user_id
            order.save(update_fields=["status", "updated_by", "updated_at"])
        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.FULFILMENT_PACKED, request=request)
        return fulfilment

    @staticmethod
    def get_allowed_transitions(current):
        allowed = {
            FulfilmentStatus.PENDING: (FulfilmentStatus.PICKING, FulfilmentStatus.CANCELLED),
            FulfilmentStatus.PICKING: (FulfilmentStatus.PICKED, FulfilmentStatus.CANCELLED, FulfilmentStatus.FAILED),
            FulfilmentStatus.PICKED: (FulfilmentStatus.PACKING, FulfilmentStatus.CANCELLED, FulfilmentStatus.FAILED),
            FulfilmentStatus.PACKING: (FulfilmentStatus.PACKED, FulfilmentStatus.CANCELLED, FulfilmentStatus.FAILED),
            FulfilmentStatus.PACKED: (FulfilmentStatus.READY_FOR_DISPATCH, FulfilmentStatus.CANCELLED),
            FulfilmentStatus.READY_FOR_DISPATCH: (FulfilmentStatus.DISPATCHED, FulfilmentStatus.CANCELLED),
            FulfilmentStatus.DISPATCHED: (),
            FulfilmentStatus.CANCELLED: (),
            FulfilmentStatus.FAILED: (),
        }
        return allowed.get(current, ())