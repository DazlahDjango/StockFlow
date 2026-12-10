# apps/suppliers/tests/concurrency/test_quota_concurrency.py

import threading

from apps.suppliers.constants import SupplierQuotaKey
from apps.suppliers.services.context import get_context
from apps.suppliers.services.quota import ensure_default_quotas, get_quota, increment_usage, set_quota_limit, set_quota_usage

__all__ = [
    "test_quota_increment_from_threads_accumulates",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def test_quota_increment_from_threads_accumulates(actor, tenant):
    from django.db import connection

    set_quota_limit(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, limit=1000)
    set_quota_usage(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, used=0)

    def _increment():
        try:
            increment_usage(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, amount=1)
        finally:
            connection.close()

    threads = [threading.Thread(target=_increment) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    payload = get_quota(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS)
    assert payload["used"] == 5