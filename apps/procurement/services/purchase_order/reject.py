from django.db import transaction
from django.utils import timezone

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ProcurementEvent, PurchaseOrderStatus
from apps.procurement.exceptions import PurchaseOrderStateTransitionError
from apps.procurement.services.audit import ProcurementAudit
from apps.procurement.validators import validate_rejection_reason


@transaction.atomic
def reject_purchase_order(*, actor, purchase_order, reason, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.order.reject")
    ProcurementAssertions.assert_order_in_tenant(actor, purchase_order)

    validate_rejection_reason(reason)

    if purchase_order.status not in (PurchaseOrderStatus.SUBMITTED, PurchaseOrderStatus.PENDING_APPROVAL):
        raise PurchaseOrderStateTransitionError("Purchase order cannot be rejected in its current status.", details={"status": purchase_order.status})

    before = purchase_order
    purchase_order.mark_rejected(by=actor.user, at=timezone.now())

    ProcurementAudit.record_order(
        order=purchase_order,
        actor=actor,
        tenant=purchase_order.tenant,
        event_code=ProcurementEvent.ORDER_REJECTED,
        before=before,
        metadata={"reason": reason},
    )
    return purchase_order