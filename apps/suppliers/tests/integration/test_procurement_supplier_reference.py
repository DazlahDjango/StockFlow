# apps/suppliers/tests/integration/test_procurement_supplier_reference.py

import pytest

from apps.suppliers.constants import SupplierStatus
from apps.suppliers.exceptions import SupplierNotFoundError, SupplierNotPurchasableError
from apps.suppliers.services.references import (
    assert_supplier_usable_for_procurement,
    get_supplier_for_procurement,
    list_suppliers_for_procurement,
)

__all__ = [
    "test_get_supplier_for_procurement_returns_active",
    "test_get_supplier_for_procurement_blocks_cross_tenant",
    "test_assert_supplier_usable_for_procurement_accepts_active",
    "test_assert_supplier_usable_for_procurement_rejects_blocked",
    "test_assert_supplier_usable_for_procurement_rejects_not_active",
    "test_list_suppliers_for_procurement_excludes_blocked",
    "test_list_suppliers_for_procurement_excludes_inactive",
    "test_list_suppliers_for_procurement_tenant_scoped",
]


def test_get_supplier_for_procurement_returns_active(tenant, supplier):
    supplier.status = SupplierStatus.ACTIVE
    supplier.save()
    result = get_supplier_for_procurement(tenant=tenant, supplier_id=supplier.pk)
    assert result.pk == supplier.pk


def test_get_supplier_for_procurement_blocks_cross_tenant(other_tenant, supplier):
    supplier.status = SupplierStatus.ACTIVE
    supplier.save()
    with pytest.raises(SupplierNotFoundError):
        get_supplier_for_procurement(tenant=other_tenant, supplier_id=supplier.pk)


def test_assert_supplier_usable_for_procurement_accepts_active(tenant, supplier):
    supplier.status = SupplierStatus.ACTIVE
    supplier.save()
    result = assert_supplier_usable_for_procurement(tenant=tenant, supplier_id=supplier.pk)
    assert result.pk == supplier.pk


def test_assert_supplier_usable_for_procurement_rejects_blocked(tenant, supplier):
    supplier.status = SupplierStatus.ACTIVE
    supplier.is_blocked_for_procurement = True
    supplier.save()
    with pytest.raises(SupplierNotPurchasableError):
        assert_supplier_usable_for_procurement(tenant=tenant, supplier_id=supplier.pk)


def test_assert_supplier_usable_for_procurement_rejects_not_active(tenant, supplier):
    supplier.status = SupplierStatus.INACTIVE
    supplier.save()
    with pytest.raises(SupplierNotPurchasableError):
        assert_supplier_usable_for_procurement(tenant=tenant, supplier_id=supplier.pk)


def test_list_suppliers_for_procurement_excludes_blocked(tenant, supplier):
    supplier.status = SupplierStatus.ACTIVE
    supplier.is_blocked_for_procurement = True
    supplier.save()
    results = list(list_suppliers_for_procurement(tenant=tenant))
    assert all(s.pk != supplier.pk for s in results)


def test_list_suppliers_for_procurement_excludes_inactive(tenant, supplier):
    supplier.status = SupplierStatus.INACTIVE
    supplier.save()
    results = list(list_suppliers_for_procurement(tenant=tenant))
    assert all(s.pk != supplier.pk for s in results)


def test_list_suppliers_for_procurement_tenant_scoped(tenant, other_supplier, supplier):
    supplier.status = SupplierStatus.ACTIVE
    supplier.save()
    other_supplier.status = SupplierStatus.ACTIVE
    other_supplier.save()
    results = list(list_suppliers_for_procurement(tenant=tenant))
    ids = {s.pk for s in results}
    assert supplier.pk in ids
    assert other_supplier.pk not in ids