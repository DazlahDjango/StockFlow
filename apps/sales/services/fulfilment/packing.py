# apps/sales/services/fulfilment/packing.py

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

__all__ = ["PackingService"]


class PackingService:
    @staticmethod
    @transaction.atomic
    def start_packing(*, actor, fulfilment, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_PACK)
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.status not in {FulfilmentStatus.PICKED, FulfilmentStatus.PACKING}:
            raise FulfilmentNotMutable("Fulfilment is not in a packing-eligible state.")
        fulfilment = FulfilmentStateService.transition_status(actor=actor, fulfilment=fulfilment, target_status=FulfilmentStatus.PACKING, request=request)
        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.FULFILMENT_PACKED, metadata={"stage": "started"}, request=request)
        return fulfilment

    @staticmethod
    @transaction.atomic
    def record_pack(*, actor, fulfilment, packed_quantity, request=None, notes=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_PACK)
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.status not in {FulfilmentStatus.PACKING, FulfilmentStatus.PACKED}:
            raise FulfilmentNotMutable("Fulfilment is not in a packing state.")
        packed = validate_quantity(packed_quantity, allow_zero=True)
        if packed > fulfilment.quantity_required:
            raise SalesValidationError("Packed quantity exceeds required quantity.")
        fulfilment.quantity_fulfilled = packed
        if notes:
            fulfilment.notes = notes
        fulfilment.updated_by_id = actor.user_id
        fulfilment.save(update_fields=["quantity_fulfilled", "notes", "updated_by", "updated_at"])
        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.FULFILMENT_PACKED, metadata={"packed_quantity": str(packed)}, request=request)
        return fulfilment

    @staticmethod
    @transaction.atomic
    def complete_packing(*, actor, fulfilment, request=None, notes=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_PACK)
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.quantity_fulfilled <= 0:
            raise SalesValidationError("Cannot complete packing with zero packed quantity.")
        if notes:
            fulfilment.notes = notes
        fulfilment = FulfilmentStateService.transition_status(actor=actor, fulfilment=fulfilment, target_status=FulfilmentStatus.PACKED, request=request)
        fulfilment = FulfilmentStateService.transition_status(actor=actor, fulfilment=fulfilment, target_status=FulfilmentStatus.READY_FOR_DISPATCH, request=request)
        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.FULFILMENT_PACKED, request=request)
        return fulfilment

    @staticmethod
    @transaction.atomic
    def mark_ready_for_dispatch(*, actor, fulfilment, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_PACK)
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.status != FulfilmentStatus.PACKED:
            raise FulfilmentNotMutable("Only packed fulfilments can be marked ready for dispatch.")
        fulfilment = FulfilmentStateService.transition_status(actor=actor, fulfilment=fulfilment, target_status=FulfilmentStatus.READY_FOR_DISPATCH, request=request)
        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.FULFILMENT_PACKED, metadata={"stage": "ready_for_dispatch"}, request=request)
        return fulfilment

    @staticmethod
    @transaction.atomic
    def fail_packing(*, actor, fulfilment, reason="", request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_PACK)
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        if fulfilment is None:
            raise FulfilmentNotMutable("Fulfilment is required.")
        if fulfilment.status not in {FulfilmentStatus.PICKING, FulfilmentStatus.PICKED, FulfilmentStatus.PACKING}:
            raise FulfilmentNotMutable("Fulfilment cannot be failed in its current state.")
        if not reason:
            raise SalesValidationError("A failure reason is required.")
        fulfilment = FulfilmentStateService.transition_status(actor=actor, fulfilment=fulfilment, target_status=FulfilmentStatus.FAILED, request=request, extra_fields={"notes": reason})
        SalesAudit.record_fulfilment(fulfilment=fulfilment, actor=actor.user_id, event_code=SalesEventType.FULFILMENT_PACKED, metadata={"failed_reason": reason}, request=request)
        return fulfilment