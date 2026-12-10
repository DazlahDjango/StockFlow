# apps/suppliers/tests/concurrency/test_supplier_concurrency.py

import threading
from decimal import Decimal

import pytest

from apps.suppliers.services.context import get_context
from apps.suppliers.services.supplier import create_supplier

__all__ = [
    "test_concurrent_creates_with_same_code_only_one_succeeds",
    "test_concurrent_creates_with_different_codes_both_succeed",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def test_concurrent_creates_with_same_code_only_one_succeeds(actor, tenant):
    from django.db import connection

    results = []
    errors = []

    def _attempt(index):
        try:
            supplier = create_supplier(
                context=_ctx(actor, tenant),
                payload={"name": f"Concurrent {index}", "code": "RACE-CODE", "slug": f"concurrent-{index}"},
            )
            results.append(supplier.pk)
        except Exception as exc:
            errors.append(exc)
        finally:
            connection.close()

    threads = [threading.Thread(target=_attempt, args=(i,)) for i in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    from apps.suppliers.models import Supplier
    matching = Supplier.objects.for_tenant(tenant).filter(code="RACE-CODE", is_deleted=False).count()
    assert matching == 1
    assert len(results) == 1
    assert len(errors) == 2


def test_concurrent_creates_with_different_codes_both_succeed(actor, tenant):
    from django.db import connection

    results = []

    def _attempt(index):
        try:
            supplier = create_supplier(
                context=_ctx(actor, tenant),
                payload={"name": f"Par {index}", "code": f"PAR-{index}", "slug": f"par-{index}"},
            )
            results.append(supplier.pk)
        finally:
            connection.close()

    threads = [threading.Thread(target=_attempt, args=(i,)) for i in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert len(results) == 2