import pytest

from apps.procurement.constants import ApprovalDecision, ApprovalStatus, ApprovalTargetType
from apps.procurement.services.approval import request_approval


pytestmark = pytest.mark.django_db


def _base_url(tenant):
    return f"/api/t/{tenant.slug}/procurement/approvals/"


def _detail_url(tenant, approval_id):
    return f"/api/t/{tenant.slug}/procurement/approvals/{approval_id}/"


def _decide_url(tenant, approval_id):
    return f"/api/t/{tenant.slug}/procurement/approvals/{approval_id}/decide/"


def test_list_requires_auth(tenant):
    from rest_framework.test import APIClient
    client = APIClient()
    response = client.get(_base_url(tenant))
    assert response.status_code in (401, 403)


def test_list_returns_paginated(api_client_for, tenant, owner_user, actor, purchase_order):
    request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    client = api_client_for(owner_user)
    response = client.get(_base_url(tenant))
    assert response.status_code == 200


def test_list_filters_by_status(api_client_for, tenant, owner_user, actor, purchase_order):
    request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    client = api_client_for(owner_user)
    response = client.get(f"{_base_url(tenant)}?status=pending")
    assert response.status_code == 200


def test_detail_success(api_client_for, tenant, owner_user, actor, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    client = api_client_for(owner_user)
    response = client.get(_detail_url(tenant, approval.pk))
    assert response.status_code == 200


def test_decide_approve(api_client_for, tenant, owner_user, actor, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    client = api_client_for(owner_user)
    response = client.post(_decide_url(tenant, approval.pk), data={"decision": ApprovalDecision.APPROVE, "note": "ok"}, format="json")
    assert response.status_code == 200
    approval.refresh_from_db()
    assert approval.status == ApprovalStatus.APPROVED


def test_decide_reject(api_client_for, tenant, owner_user, actor, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    client = api_client_for(owner_user)
    response = client.post(_decide_url(tenant, approval.pk), data={"decision": ApprovalDecision.REJECT, "note": "no"}, format="json")
    assert response.status_code == 200
    approval.refresh_from_db()
    assert approval.status == ApprovalStatus.REJECTED


def test_decide_invalid_decision(api_client_for, tenant, owner_user, actor, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    client = api_client_for(owner_user)
    response = client.post(_decide_url(tenant, approval.pk), data={"decision": "bogus"}, format="json")
    assert response.status_code in (400, 422)


def test_decide_twice_fails(api_client_for, tenant, owner_user, actor, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    client = api_client_for(owner_user)
    client.post(_decide_url(tenant, approval.pk), data={"decision": ApprovalDecision.APPROVE}, format="json")
    response = client.post(_decide_url(tenant, approval.pk), data={"decision": ApprovalDecision.APPROVE}, format="json")
    assert response.status_code in (400, 403, 409, 422)