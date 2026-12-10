# apps/sales/tests/services/test_order_approval.py

import pytest

from apps.sales.constants import ApprovalStatus, SalesOrderStatus
from apps.sales.exceptions import OrderApprovalRejected, SalesValidationError
from apps.sales.services.order.order_approval import OrderApprovalService
from apps.sales.tests.factories.sales_order import SalesOrderFactory
from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory


@pytest.mark.django_db
def test_submit_for_approval(sales_actor, sales_tenant):
    order = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.DRAFT)
    SalesOrderLineFactory(order=order)
    updated = OrderApprovalService.submit_for_approval(actor=sales_actor, order=order)
    assert updated.status == SalesOrderStatus.PENDING_APPROVAL
    assert updated.approval_status == ApprovalStatus.PENDING


@pytest.mark.django_db
def test_submit_rejects_non_draft(sales_actor, sales_tenant):
    order = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.CONFIRMED)
    SalesOrderLineFactory(order=order)
    with pytest.raises(SalesValidationError):
        OrderApprovalService.submit_for_approval(actor=sales_actor, order=order)


@pytest.mark.django_db
def test_approve_pending(sales_actor, sales_tenant):
    order = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.PENDING_APPROVAL, approval_status=ApprovalStatus.PENDING)
    SalesOrderLineFactory(order=order)
    approved = OrderApprovalService.approve(actor=sales_actor, order=order)
    assert approved.approval_status == ApprovalStatus.APPROVED
    assert approved.approved_by_id == sales_actor.user_id


@pytest.mark.django_db
def test_reject_requires_reason(sales_actor, sales_tenant):
    order = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.PENDING_APPROVAL, approval_status=ApprovalStatus.PENDING)
    with pytest.raises(SalesValidationError):
        OrderApprovalService.reject(actor=sales_actor, order=order, reason="")


@pytest.mark.django_db
def test_reject_transitions_to_draft(sales_actor, sales_tenant):
    order = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.PENDING_APPROVAL, approval_status=ApprovalStatus.PENDING)
    with pytest.raises(OrderApprovalRejected):
        OrderApprovalService.reject(actor=sales_actor, order=order, reason="out of budget")
    order.refresh_from_db()
    assert order.status == SalesOrderStatus.DRAFT
    assert order.approval_status == ApprovalStatus.REJECTED


@pytest.mark.django_db
def test_escalate(sales_actor, sales_tenant):
    order = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.PENDING_APPROVAL, approval_status=ApprovalStatus.PENDING)
    escalated = OrderApprovalService.escalate(actor=sales_actor, order=order, reason="needs CFO")
    assert escalated.approval_status == ApprovalStatus.ESCALATED


@pytest.mark.django_db
def test_withdraw(sales_actor, sales_tenant):
    order = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.PENDING_APPROVAL, approval_status=ApprovalStatus.PENDING)
    withdrawn = OrderApprovalService.withdraw(actor=sales_actor, order=order, reason="changed")
    assert withdrawn.approval_status == ApprovalStatus.NOT_REQUIRED
    assert withdrawn.status == SalesOrderStatus.DRAFT