from django.db import transaction
from django.utils import timezone

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ApprovalStatus, ApprovalTargetType, ProcurementEvent
from apps.procurement.exceptions import ProcurementApprovalError
from apps.procurement.models import Approval
from apps.procurement.services.approval.policy import evaluate_policy
from apps.procurement.services.audit import ProcurementAudit


@transaction.atomic
def request_approval(*, actor, tenant, target_type, target_id, request_obj=None, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.approval.act" if False else "procurement.request.approve")
    ProcurementAssertions.assert_tenant(actor, tenant.pk)

    if target_type not in (ApprovalTargetType.PURCHASE_REQUEST, ApprovalTargetType.PURCHASE_ORDER):
        raise ProcurementApprovalError("Unsupported approval target type.", details={"target_type": target_type})

    policy = evaluate_policy(tenant=tenant, target_type=target_type)
    if not policy["required"]:
        return None

    existing = Approval.objects.for_tenant(tenant).for_target(target_type, target_id).pending().first()
    if existing is not None:
        return existing

    step_count = max(int(policy.get("steps", 1)), 1)
    approvals = []
    for step_order in range(1, step_count + 1):
        approval = Approval.objects.create(
            tenant=tenant,
            target_type=target_type,
            target_id=str(target_id),
            step_order=step_order,
            status=ApprovalStatus.PENDING,
            created_by=actor.user,
            updated_by=actor.user,
        )
        approvals.append(approval)
        ProcurementAudit.record_approval(
            approval=approval,
            actor=actor,
            tenant=tenant,
            event_code=ProcurementEvent.APPROVAL_REQUESTED,
            metadata={"target_type": target_type, "target_id": str(target_id), "step_order": step_order},
        )
    return approvals[0] if approvals else None