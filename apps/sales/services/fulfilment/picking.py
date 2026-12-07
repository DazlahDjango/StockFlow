# apps/sales/services/fulfilment/picking.py

from decimal import Decimal

from django.db import transaction

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import (
    FulfilmentStatus,
    SalesEventType,
)
from apps.sales.exceptions import (
    FulfilmentNotMutable,
    SalesValidationError,
)
from apps.sales.services.fulfilment.fulfilment_state import FulfilmentStateService
from apps.sales.services.sales_audit.sales_audit import SalesAudit
from apps.sales.validators import validate_quantity

__all__ = ["PickingService"]


class PickingService:
    @staticmethod
    @transaction.atomic
    def start_picking(*, actor, fulfilment, request=None, assigned_to_id=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_PICK)
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.status != FulfilmentStatus.PENDING:
            raise FulfilmentNotMutable("Fulfilment is not in a picking-eligible state.")
        extra = {}
        if assigned_to_id is not None:
            extra["assigned_to_id"] = assigned_to_id
        fulfilment = FulfilmentStateService.transition_status(actor=actor, fulfilment=fulfilment, target_status=FulfilmentStatus.PICKING, request=request, extra_fields=extra)
        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.FULFILMENT_STARTED, request=request)
        return fulfilment

    @staticmethod
    @transaction.atomic
    def record_pick(*, actor, fulfilment, picked_quantity, request=None, notes=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_PICK)
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.status not in {FulfilmentStatus.PICKING, FulfilmentStatus.PICKED}:
            raise FulfilmentNotMutable("Fulfilment is not in a picking state.")
        picked = validate_quantity(picked_quantity, allow_zero=True)
        if picked > fulfilment.quantity_required:
            raise SalesValidationError("Picked quantity exceeds required quantity.")
        fulfilment.quantity_fulfilled = picked
        fulfilment.notes = notes or fulfilment.notes
        fulfilment.updated_by_id = actor.user_id
        fulfilment.save(update_fields=["quantity_fulfilled", "notes", "updated_by", "updated_at"])
        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.FULFILMENT_PICKED, metadata={"picked_quantity": str(picked)}, request=request)
        return fulfilment

    @staticmethod
    @transaction.atomic
    def complete_picking(*, actor, fulfilment, request=None, notes=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_PICK)
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.quantity_fulfilled <= 0:
            raise SalesValidationError("Cannot complete picking with zero picked quantity.")
        if notes:
            fulfilment.notes = notes
        fulfilment = FulfilmentStateService.transition_status(actor=actor, fulfilment=fulfilment, target_status=FulfilmentStatus.PICKED, request=request)
        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.FULFILMENT_PICKED, request=request)
        return fulfilment

    @staticmethod
    @transaction.atomic
    def cancel_picking(*, actor, fulfilment, reason="", request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_PICK)
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.status not in {FulfilmentStatus.PENDING, FulfilmentStatus.PICKING, FulfilmentStatus.PICKED}:
            raise FulfilmentNotMutable("Fulfilment cannot be cancelled in its current state.")
        if not reason:
            raise SalesValidationError("A cancellation reason is required.")
        fulfilment = FulfilmentStateService.transition_status(actor=actor, fulfilment=fulfilment, target_status=FulfilmentStatus.CANCELLED, request=request, extra_fields={"notes": reason})
        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.FULFILMENT_PICKED, metadata={"cancelled_reason": reason}, request=request)
        return fulfilment