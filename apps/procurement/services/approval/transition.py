from django.db import transaction
from django.utils import timezone

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ApprovalDecision, ApprovalStatus, ProcurementEvent
from apps.procurement.exceptions import ProcurementApprovalError
from apps.procurement.models import Approval
from apps.procurement.services.audit import ProcurementAudit


@transaction.atomic
def act_on_approval(*, actor, approval, decision, note="", request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.approval.act")
    ProcurementAssertions.assert_approval_in_tenant(actor, approval)

    approval = Approval.objects.for_update().get(pk=approval.pk, tenant_id=actor.tenant_id)
    ProcurementAssertions.assert_approval_pending(approval)

    if decision not in ApprovalDecision.values:
        raise ProcurementApprovalError("Unsupported approval decision.", details={"decision": decision})

    before = approval
    approval.decide(decision=decision, by=actor.user, note=note, at=timezone.now())

    ProcurementAudit.record_approval(
        approval=approval,
        actor=actor,
        tenant=approval.tenant,
        event_code=ProcurementEvent.APPROVAL_DECIDED,
        before=before,
        metadata={"decision": decision},
    )
    return approval