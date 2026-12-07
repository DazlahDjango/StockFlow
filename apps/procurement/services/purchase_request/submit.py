from django.db import transaction
from django.utils import timezone

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ProcurementEvent, PurchaseRequestStatus
from apps.procurement.exceptions import ProcurementValidationError
from apps.procurement.models import PurchaseRequest
from apps.procurement.services.audit import ProcurementAudit


@transaction.atomic
def submit_purchase_request(*, actor, purchase_request, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.request.submit")
    ProcurementAssertions.assert_request_in_tenant(actor, purchase_request)
    ProcurementAssertions.assert_request_mutable(purchase_request)

    if purchase_request.status != PurchaseRequestStatus.DRAFT:
        ProcurementAssertions.assert_request_mutable(purchase_request)

    lines = list(purchase_request.lines.active())
    if not lines:
        raise ProcurementValidationError("A purchase request cannot be submitted without lines.")

    before = purchase_request
    purchase_request.mark_submitted(by=actor.user, at=timezone.now())

    ProcurementAudit.record_request(request_obj=purchase_request, actor=actor, tenant=purchase_request.tenant, event_code=ProcurementEvent.REQUEST_SUBMITTED, before=before)
    return purchase_request