# apps/suppliers/tests/services/test_references_services.py

import pytest

from apps.suppliers.constants import SupplierStatus
from apps.suppliers.exceptions import SupplierNotFoundError, SupplierNotPurchasableError
from apps.suppliers.services.references import (
    assert_supplier_usable_for_procurement,
    get_supplier_for_procurement,
    list_suppliers_for_procurement,
    supplier_capabilities_for_inventory,
    supplier_contact_for_inventory,
    supplier_for_inventory,
    supplier_metrics,
    suppliers_for_reporting,
)

__all__ = [
    "test_get_supplier_for_procurement",
    "test_assert_supplier_usable_for_procurement_raises_when_blocked",
    "test_list_suppliers_for_procurement",
    "test_supplier_for_inventory",
    "test_supplier_contact_for_inventory",
    "test_supplier_capabilities_for_inventory",
    "test_supplier_metrics_returns_counts",
    "test_suppliers_for_reporting",
    "test_get_supplier_for_procurement_raises_not_found",
]


def test_get_supplier_for_procurement(tenant, supplier):
    supplier.status = SupplierStatus.ACTIVE
    supplier.save()
    result = get_supplier_for_procurement(tenant=tenant, supplier_id=supplier.pk)
    assert result.pk == supplier.pk


def test_assert_supplier_usable_for_procurement_raises_when_blocked(tenant, supplier):
    supplier.status = SupplierStatus.ACTIVE
    supplier.is_blocked_for_procurement = True
    supplier.save()
    with pytest.raises(SupplierNotPurchasableError):
        assert_supplier_usable_for_procurement(tenant=tenant, supplier_id=supplier.pk)


def test_list_suppliers_for_procurement(tenant, supplier):
    supplier.status = SupplierStatus.ACTIVE
    supplier.save()
    results = list_suppliers_for_procurement(tenant=tenant)
    assert any(s.pk == supplier.pk for s in results)


def test_supplier_for_inventory(tenant, supplier):
    result = supplier_for_inventory(tenant=tenant, supplier_id=supplier.pk)
    assert result.pk == supplier.pk


def test_supplier_contact_for_inventory(tenant, supplier, supplier_contact):
    result = supplier_contact_for_inventory(tenant=tenant, supplier_id=supplier.pk)
    assert result is None or result.pk == supplier_contact.pk


def test_supplier_capabilities_for_inventory(tenant, supplier):
    supplier.capabilities = ["import"]
    supplier.save()
    assert supplier_capabilities_for_inventory(tenant=tenant, supplier_id=supplier.pk) == ["import"]


def test_supplier_metrics_returns_counts(tenant, supplier):
    supplier.status = SupplierStatus.ACTIVE
    supplier.save()
    metrics = supplier_metrics(tenant=tenant)
    assert metrics["total"] >= 1
    assert metrics["active"] >= 1


def test_suppliers_for_reporting(tenant, supplier):
    results = suppliers_for_reporting(tenant=tenant)
    assert results.count() >= 1


def test_get_supplier_for_procurement_raises_not_found(tenant):
    with pytest.raises(SupplierNotFoundError):
        get_supplier_for_procurement(tenant=tenant, supplier_id=999_999_999)