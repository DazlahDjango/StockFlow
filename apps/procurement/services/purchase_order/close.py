from django.db import transaction
from django.utils import timezone

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ProcurementEvent
from apps.procurement.services.audit import ProcurementAudit


@transaction.atomic
def close_purchase_order(*, actor, purchase_order, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.order.close")
    ProcurementAssertions.assert_order_in_tenant(actor, purchase_order)
    ProcurementAssertions.assert_order_closable(purchase_order)

    before = purchase_order
    purchase_order.mark_closed(by=actor.user, at=timezone.now())

    ProcurementAudit.record_order(order=purchase_order, actor=actor, tenant=purchase_order.tenant, event_code=ProcurementEvent.ORDER_CLOSED, before=before)
    return purchase_order