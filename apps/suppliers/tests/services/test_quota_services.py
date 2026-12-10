# apps/suppliers/tests/services/test_quota_services.py

import pytest

from apps.suppliers.constants import SUPPLIER_DEFAULT_QUOTAS, SupplierQuotaKey
from apps.suppliers.exceptions import SupplierQuotaExceededError, SupplierQuotaNotFoundError
from apps.suppliers.services.context import get_context
from apps.suppliers.services.quota import (
    decrement_usage,
    enforce_capacity,
    ensure_default_quotas,
    get_all_quotas,
    get_quota,
    get_quota_snapshot,
    has_capacity,
    increment_usage,
    reset_usage,
    set_quota_limit,
    set_quota_usage,
)

__all__ = [
    "test_get_quota_returns_default_when_missing",
    "test_set_quota_limit_persists",
    "test_set_quota_usage_persists",
    "test_increment_and_decrement_usage",
    "test_reset_usage_to_zero",
    "test_has_capacity_returns_expected",
    "test_enforce_capacity_raises_when_exceeded",
    "test_ensure_default_quotas_creates_all",
    "test_get_all_quotas",
    "test_get_quota_snapshot",
    "test_set_quota_limit_rejects_invalid_key",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def test_get_quota_returns_default_when_missing(actor, tenant):
    payload = get_quota(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS)
    assert payload["limit"] == SUPPLIER_DEFAULT_QUOTAS[SupplierQuotaKey.MAX_SUPPLIERS]
    assert payload["used"] == 0


def test_set_quota_limit_persists(actor, tenant):
    quota = set_quota_limit(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, limit=500)
    assert quota.limit == 500


def test_set_quota_usage_persists(actor, tenant):
    quota = set_quota_usage(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, used=12)
    assert quota.used == 12


def test_increment_and_decrement_usage(actor, tenant):
    set_quota_usage(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, used=0)
    increment_usage(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, amount=3)
    assert get_quota(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS)["used"] == 3
    decrement_usage(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, amount=2)
    assert get_quota(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS)["used"] == 1


def test_reset_usage_to_zero(actor, tenant):
    set_quota_usage(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, used=42)
    reset_usage(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS)
    assert get_quota(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS)["used"] == 0


def test_has_capacity_returns_expected(actor, tenant):
    set_quota_limit(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, limit=5)
    set_quota_usage(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, used=3)
    assert has_capacity(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, increment=1) is True
    assert has_capacity(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, increment=3) is False


def test_enforce_capacity_raises_when_exceeded(actor, tenant):
    set_quota_limit(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, limit=2)
    set_quota_usage(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, used=2)
    with pytest.raises(SupplierQuotaExceededError):
        enforce_capacity(context=_ctx(actor, tenant), key=SupplierQuotaKey.MAX_SUPPLIERS, increment=1)


def test_ensure_default_quotas_creates_all(actor, tenant):
    ensure_default_quotas(context=_ctx(actor, tenant))
    quotas = get_all_quotas(context=_ctx(actor, tenant))
    assert len(quotas) == len(SupplierQuotaKey.values)


def test_get_all_quotas(actor, tenant):
    ensure_default_quotas(context=_ctx(actor, tenant))
    quotas = get_all_quotas(context=_ctx(actor, tenant))
    assert isinstance(quotas, list)


def test_get_quota_snapshot(actor, tenant):
    ensure_default_quotas(context=_ctx(actor, tenant))
    snapshot = get_quota_snapshot(context=_ctx(actor, tenant))
    assert isinstance(snapshot, list)
    assert any(entry["key"] == SupplierQuotaKey.MAX_SUPPLIERS for entry in snapshot)


def test_set_quota_limit_rejects_invalid_key(actor, tenant):
    with pytest.raises(SupplierQuotaNotFoundError):
        set_quota_limit(context=_ctx(actor, tenant), key="unknown.quota", limit=1)