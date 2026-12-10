import pytest

from apps.procurement.constants import ApprovalDecision, ApprovalStatus, ApprovalTargetType
from apps.procurement.exceptions import ProcurementApprovalError
from apps.procurement.models import Approval
from apps.procurement.services.approval import (
    act_on_approval,
    evaluate_policy,
    request_approval,
    resolve_policy,
)


pytestmark = pytest.mark.django_db


def test_resolve_policy_defaults(tenant):
    policy = resolve_policy(tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER)
    assert policy["required"] is True
    assert policy["steps"] == 1


def test_resolve_policy_rejects_unknown_target(tenant):
    with pytest.raises(ProcurementApprovalError):
        resolve_policy(tenant=tenant, target_type="bogus")


def test_evaluate_policy_returns_required_flag(tenant):
    policy = evaluate_policy(tenant=tenant, target_type=ApprovalTargetType.PURCHASE_REQUEST)
    assert "required" in policy


def test_request_approval_creates_step(actor, tenant, purchase_order):
    approval = request_approval(
        actor=actor,
        tenant=tenant,
        target_type=ApprovalTargetType.PURCHASE_ORDER,
        target_id=purchase_order.pk,
    )
    assert approval is not None
    assert approval.status == ApprovalStatus.PENDING
    assert approval.target_type == ApprovalTargetType.PURCHASE_ORDER
    assert str(approval.target_id) == str(purchase_order.pk)


def test_request_approval_idempotent(actor, tenant, purchase_order):
    a1 = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    a2 = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    assert a1.pk == a2.pk


def test_request_approval_rejects_unknown_target_type(actor, tenant, purchase_order):
    with pytest.raises(ProcurementApprovalError):
        request_approval(actor=actor, tenant=tenant, target_type="bogus", target_id=purchase_order.pk)


def test_act_on_approval_approve(actor, tenant, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    result = act_on_approval(actor=actor, approval=approval, decision=ApprovalDecision.APPROVE, note="ok")
    assert result.status == ApprovalStatus.APPROVED
    assert result.decision == ApprovalDecision.APPROVE
    assert result.decided_by_id == int(actor.user_id)


def test_act_on_approval_reject(actor, tenant, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    result = act_on_approval(actor=actor, approval=approval, decision=ApprovalDecision.REJECT, note="no")
    assert result.status == ApprovalStatus.REJECTED


def test_act_on_approval_rejects_invalid_decision(actor, tenant, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    with pytest.raises(ProcurementApprovalError):
        act_on_approval(actor=actor, approval=approval, decision="bogus")


def test_act_on_approval_twice_fails(actor, tenant, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    act_on_approval(actor=actor, approval=approval, decision=ApprovalDecision.APPROVE)
    with pytest.raises(Exception):
        act_on_approval(actor=actor, approval=approval, decision=ApprovalDecision.APPROVE)


def test_act_on_approval_cross_tenant_fails(actor, tenant, other_tenant, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    approval.tenant = other_tenant
    approval.save(update_fields=["tenant"])
    with pytest.raises(Exception):
        act_on_approval(actor=actor, approval=approval, decision=ApprovalDecision.APPROVE)