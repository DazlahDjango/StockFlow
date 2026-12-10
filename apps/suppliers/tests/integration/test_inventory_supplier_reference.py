# apps/suppliers/tests/integration/test_inventory_supplier_reference.py

import pytest

from apps.suppliers.exceptions import SupplierNotFoundError
from apps.suppliers.services.references import (
    supplier_capabilities_for_inventory,
    supplier_contact_for_inventory,
    supplier_for_inventory,
)

__all__ = [
    "test_supplier_for_inventory_returns_supplier",
    "test_supplier_for_inventory_blocks_cross_tenant",
    "test_supplier_contact_for_inventory_returns_primary",
    "test_supplier_contact_for_inventory_returns_specific",
    "test_supplier_capabilities_for_inventory_returns_list",
]


def test_supplier_for_inventory_returns_supplier(tenant, supplier):
    result = supplier_for_inventory(tenant=tenant, supplier_id=supplier.pk)
    assert result.pk == supplier.pk


def test_supplier_for_inventory_blocks_cross_tenant(other_tenant, supplier):
    with pytest.raises(SupplierNotFoundError):
        supplier_for_inventory(tenant=other_tenant, supplier_id=supplier.pk)


def test_supplier_contact_for_inventory_returns_primary(tenant, supplier, supplier_contact):
    supplier_contact.is_primary = True
    supplier_contact.save()
    result = supplier_contact_for_inventory(tenant=tenant, supplier_id=supplier.pk)
    assert result.pk == supplier_contact.pk


def test_supplier_contact_for_inventory_returns_specific(tenant, supplier, supplier_contact):
    result = supplier_contact_for_inventory(tenant=tenant, supplier_id=supplier.pk, contact_id=supplier_contact.pk)
    assert result.pk == supplier_contact.pk


def test_supplier_capabilities_for_inventory_returns_list(tenant, supplier):
    supplier.capabilities = ["import", "dropship"]
    supplier.save()
    assert supplier_capabilities_for_inventory(tenant=tenant, supplier_id=supplier.pk) == ["import", "dropship"]