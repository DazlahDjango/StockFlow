from django.db import transaction
from django.utils import timezone

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ProcurementEvent, PurchaseOrderStatus
from apps.procurement.exceptions import ProcurementValidationError
from apps.procurement.services.audit import ProcurementAudit


@transaction.atomic
def submit_purchase_order(*, actor, purchase_order, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.order.submit")
    ProcurementAssertions.assert_order_in_tenant(actor, purchase_order)
    ProcurementAssertions.assert_order_mutable(purchase_order)

    if purchase_order.status != PurchaseOrderStatus.DRAFT:
        ProcurementAssertions.assert_order_mutable(purchase_order)

    lines = list(purchase_order.lines.active())
    if not lines:
        raise ProcurementValidationError("A purchase order cannot be submitted without lines.")

    before = purchase_order
    purchase_order.mark_pending_approval(by=actor.user, at=timezone.now())

    ProcurementAudit.record_order(order=purchase_order, actor=actor, tenant=purchase_order.tenant, event_code=ProcurementEvent.ORDER_SUBMITTED, before=before)
    return purchase_order