from django.db import transaction
from django.utils import timezone

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ProcurementEvent, PurchaseRequestStatus
from apps.procurement.exceptions import PurchaseRequestStateTransitionError
from apps.procurement.models import PurchaseRequest
from apps.procurement.services.audit import ProcurementAudit
from apps.procurement.validators import validate_cancellation_reason


@transaction.atomic
def cancel_purchase_request(*, actor, purchase_request, reason, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.request.cancel")
    ProcurementAssertions.assert_request_in_tenant(actor, purchase_request)

    validate_cancellation_reason(reason)

    if purchase_request.status in (PurchaseRequestStatus.CANCELLED, PurchaseRequestStatus.CONVERTED, PurchaseRequestStatus.CLOSED):
        raise PurchaseRequestStateTransitionError("Purchase request cannot be cancelled in its current status.", details={"status": purchase_request.status})

    before = purchase_request
    purchase_request.mark_cancelled(by=actor.user, at=timezone.now())

    ProcurementAudit.record_request(
        request_obj=purchase_request,
        actor=actor,
        tenant=purchase_request.tenant,
        event_code=ProcurementEvent.REQUEST_CANCELLED,
        before=before,
        metadata={"reason": reason},
    )
    return purchase_request