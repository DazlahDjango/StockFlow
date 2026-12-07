from django.db import transaction
from django.utils import timezone

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ProcurementEvent, PurchaseOrderStatus
from apps.procurement.exceptions import PurchaseOrderStateTransitionError
from apps.procurement.services.audit import ProcurementAudit


@transaction.atomic
def approve_purchase_order(*, actor, purchase_order, note="", request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.order.approve")
    ProcurementAssertions.assert_order_in_tenant(actor, purchase_order)

    if purchase_order.status not in (PurchaseOrderStatus.SUBMITTED, PurchaseOrderStatus.PENDING_APPROVAL):
        raise PurchaseOrderStateTransitionError("Purchase order cannot be approved in its current status.", details={"status": purchase_order.status})

    before = purchase_order
    purchase_order.mark_approved(by=actor.user, at=timezone.now())

    ProcurementAudit.record_order(
        order=purchase_order,
        actor=actor,
        tenant=purchase_order.tenant,
        event_code=ProcurementEvent.ORDER_APPROVED,
        before=before,
        metadata={"note": note} if note else None,
    )
    return purchase_order