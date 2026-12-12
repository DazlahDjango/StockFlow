import pytest
from apps.accounts.exceptions import PermissionDeniedError
from apps.procurement.constants import ApprovalDecision, ApprovalStatus, ApprovalTargetType
from apps.procurement.exceptions import ProcurementPermissionDenied
from apps.procurement.models import Approval
from apps.procurement.services.approval import act_on_approval, request_approval


pytestmark = pytest.mark.django_db


def test_request_approval_persists_tenant(actor, tenant, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    assert approval.tenant_id == tenant.pk


def test_request_approval_scoped_lookup(actor, tenant, other_tenant, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    assert Approval.objects.for_tenant(tenant).filter(pk=approval.pk).exists()
    assert not Approval.objects.for_tenant(other_tenant).filter(pk=approval.pk).exists()


def test_act_on_approval_rejects_cross_tenant(actor, tenant, other_tenant, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    approval.tenant = other_tenant
    approval.save(update_fields=["tenant"])
    with pytest.raises((ProcurementPermissionDenied, PermissionDeniedError)):
        act_on_approval(actor=actor, approval=approval, decision=ApprovalDecision.APPROVE)


def test_request_approval_same_target_id_different_tenant(actor, other_actor, tenant, other_tenant, purchase_order):
    a1 = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    a2 = request_approval(actor=other_actor, tenant=other_tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    assert a1.pk != a2.pk
    assert a1.tenant_id == tenant.pk
    assert a2.tenant_id == other_tenant.pk


def test_decide_only_own_tenant(actor, other_actor, tenant, other_tenant, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    with pytest.raises((ProcurementPermissionDenied, PermissionDeniedError)):
        act_on_approval(actor=other_actor, approval=approval, decision=ApprovalDecision.APPROVE)


def test_approval_remains_pending_after_cross_tenant_attempt(actor, tenant, other_tenant, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    approval.tenant = other_tenant
    approval.save(update_fields=["tenant"])
    with pytest.raises((ProcurementPermissionDenied, PermissionDeniedError)):
        act_on_approval(actor=actor, approval=approval, decision=ApprovalDecision.APPROVE)
    approval.refresh_from_db()
    assert approval.status == ApprovalStatus.PENDING