from django.db import transaction
from django.utils import timezone

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ProcurementEvent
from apps.procurement.services.audit import ProcurementAudit
from apps.procurement.validators import validate_cancellation_reason


@transaction.atomic
def cancel_purchase_order(*, actor, purchase_order, reason, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.order.cancel")
    ProcurementAssertions.assert_order_in_tenant(actor, purchase_order)
    ProcurementAssertions.assert_order_cancellable(purchase_order)

    validate_cancellation_reason(reason)

    before = purchase_order
    purchase_order.mark_cancelled(by=actor.user, at=timezone.now())

    ProcurementAudit.record_order(
        order=purchase_order,
        actor=actor,
        tenant=purchase_order.tenant,
        event_code=ProcurementEvent.ORDER_CANCELLED,
        before=before,
        metadata={"reason": reason},
    )
    return purchase_order