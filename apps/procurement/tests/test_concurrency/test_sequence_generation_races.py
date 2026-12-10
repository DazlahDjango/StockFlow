import threading
from collections import Counter

import pytest
from django.db import connections

from apps.procurement.constants import SequenceScope
from apps.procurement.models import Sequence
from apps.procurement.services.sequence import issue_sequence_number


pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.concurrency]


def test_concurrent_sequence_issues_unique_numbers(actor, tenant):
    results = []
    errors = []

    def worker():
        try:
            ref = issue_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)
            results.append(ref)
        except Exception as exc:
            errors.append(type(exc).__name__)
        finally:
            connections.close_all()

    threads = [threading.Thread(target=worker) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert len(errors) == 0
    assert len(results) == 10
    assert len(set(results)) == 10
    counts = Counter(results)
    assert all(count == 1 for count in counts.values())


def test_sequence_persisted_after_concurrent_issue(actor, tenant):
    def worker():
        try:
            issue_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)
        finally:
            connections.close_all()

    threads = [threading.Thread(target=worker) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    seq = Sequence.objects.get(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER)
    assert seq.next_value == 6