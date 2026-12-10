import threading

import pytest
from django.db import connections

from apps.procurement.constants import ApprovalDecision, ApprovalStatus, ApprovalTargetType
from apps.procurement.models import Approval
from apps.procurement.services.approval import act_on_approval, request_approval


pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.concurrency]


def test_two_simultaneous_approvals_only_one_wins(actor, tenant, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)

    results = []
    errors = []

    def worker():
        try:
            act_on_approval(actor=actor, approval=approval, decision=ApprovalDecision.APPROVE)
            results.append("approved")
        except Exception as exc:
            errors.append(type(exc).__name__)
        finally:
            connections.close_all()

    t1 = threading.Thread(target=worker)
    t2 = threading.Thread(target=worker)
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    approval.refresh_from_db()
    assert approval.status == ApprovalStatus.APPROVED
    assert len(results) == 1
    assert len(errors) == 1


def test_duplicate_request_approval_returns_same_record(actor, tenant, purchase_order):
    a1 = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    a2 = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    assert a1.pk == a2.pk
    assert Approval.objects.for_target(ApprovalTargetType.PURCHASE_ORDER, purchase_order.pk).count() == 1