import pytest

from apps.procurement.constants import SequenceResetPolicy, SequenceScope
from apps.procurement.exceptions import ProcurementSequenceError
from apps.procurement.models import Sequence
from apps.procurement.services.sequence import (
    issue_sequence_number,
    peek_sequence_number,
    reset_sequence,
    set_sequence_active,
)


pytestmark = pytest.mark.django_db


def test_issue_sequence_number_creates_default(actor, tenant):
    ref = issue_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)
    assert ref == "PO-000001"
    seq = Sequence.objects.get(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER)
    assert seq.next_value == 2


def test_issue_sequence_number_increments(actor, tenant):
    issue_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)
    ref = issue_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)
    assert ref == "PO-000002"


def test_issue_sequence_number_is_tenant_scoped(actor, tenant, other_tenant):
    ref_a = issue_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)
    ref_b = issue_sequence_number(tenant=other_tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)
    assert ref_a == "PO-000001"
    assert ref_b == "PO-000001"


def test_issue_sequence_number_rejects_unknown_scope(tenant):
    with pytest.raises(ProcurementSequenceError):
        issue_sequence_number(tenant=tenant, scope="bogus")


def test_issue_sequence_number_rejects_disabled_sequence(actor, tenant):
    issue_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)
    seq = Sequence.objects.get(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER)
    set_sequence_active(actor=actor, tenant=tenant, sequence=seq, is_active=False)
    with pytest.raises(ProcurementSequenceError):
        issue_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)


def test_issue_sequence_number_respects_reset_daily(actor, tenant):
    from django.utils import timezone
    from datetime import timedelta
    issue_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)
    seq = Sequence.objects.get(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER)
    seq.reset_policy = SequenceResetPolicy.DAILY
    seq.last_reset_at = timezone.now() - timedelta(days=2)
    seq.next_value = 50
    seq.save()
    ref = issue_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)
    assert ref == "PO-000001"


def test_peek_sequence_number_does_not_increment(tenant):
    ref = peek_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER)
    assert ref == "PO-000001"
    ref2 = peek_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER)
    assert ref2 == "PO-000001"


def test_reset_sequence_sets_next_value(actor, tenant):
    issue_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)
    seq = Sequence.objects.get(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER)
    reset = reset_sequence(actor=actor, tenant=tenant, sequence=seq)
    assert reset.next_value == 1
    assert reset.last_reset_at is not None


def test_set_sequence_active_toggles(actor, tenant):
    seq = Sequence.objects.create(
        tenant=tenant,
        scope=SequenceScope.PURCHASE_ORDER,
        name="custom",
        prefix="PO",
        padding=6,
        step=1,
        next_value=1,
        reset_policy=SequenceResetPolicy.NEVER,
        is_active=True,
    )
    set_sequence_active(actor=actor, tenant=tenant, sequence=seq, is_active=False)
    seq.refresh_from_db()
    assert seq.is_active is False