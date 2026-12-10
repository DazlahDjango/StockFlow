# apps/suppliers/tests/unit/test_supplier_quota_model.py

from apps.suppliers.constants import SupplierQuotaKey

__all__ = [
    "test_quota_defaults",
    "test_quota_remaining_and_exceeded",
    "test_quota_unique_per_tenant",
]


def test_quota_defaults(supplier_quota):
    assert supplier_quota.key == SupplierQuotaKey.MAX_SUPPLIERS
    assert supplier_quota.used == 0


def test_quota_remaining_and_exceeded(supplier_quota):
    assert supplier_quota.is_exceeded is False
    supplier_quota.used = supplier_quota.limit
    assert supplier_quota.is_exceeded is True
    supplier_quota.used = 0
    assert supplier_quota.remaining == supplier_quota.limit


def test_quota_unique_per_tenant(supplier_quota):
    import pytest
    from django.db import IntegrityError
    from apps.suppliers.tests.factories import SupplierQuotaFactory

    with pytest.raises(IntegrityError):
        SupplierQuotaFactory(tenant=supplier_quota.tenant, key=supplier_quota.key)