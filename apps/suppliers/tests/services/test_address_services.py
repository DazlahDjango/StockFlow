# apps/suppliers/tests/services/test_address_services.py

import pytest

from apps.suppliers.constants import SupplierAddressType
from apps.suppliers.exceptions import SupplierAddressDefaultConflictError, SupplierAddressNotFoundError
from apps.suppliers.services.address import (
    create_address,
    delete_address,
    get_address,
    get_default_address,
    list_addresses,
    restore_address,
    set_default_address,
    unset_default_address,
    update_address,
)
from apps.suppliers.services.context import get_context

__all__ = [
    "test_create_address_persists",
    "test_update_address_persists",
    "test_set_default_address",
    "test_set_default_address_rejects_duplicate",
    "test_unset_default_address",
    "test_delete_and_restore_address",
    "test_get_default_address",
    "test_list_addresses",
    "test_get_address_raises_not_found",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def test_create_address_persists(actor, tenant, supplier):
    address = create_address(
        context=_ctx(actor, tenant),
        supplier=supplier,
        payload={"line1": "1 New Way", "city": "Mombasa", "country": "KE", "address_type": "shipping"},
    )
    assert address.pk is not None
    assert address.city == "Mombasa"


def test_update_address_persists(actor, tenant, supplier_address):
    updated = update_address(
        context=_ctx(actor, supplier_address.tenant),
        address=supplier_address,
        payload={"city": "Kisumu"},
    )
    assert updated.city == "Kisumu"


def test_set_default_address(actor, tenant, supplier, supplier_address):
    address = set_default_address(context=_ctx(actor, tenant), supplier=supplier, address=supplier_address)
    assert address.is_default is True


def test_set_default_address_rejects_duplicate(actor, tenant, supplier, supplier_address):
    from apps.suppliers.tests.factories import SupplierAddressFactory
    supplier_address.is_default = True
    supplier_address.save()
    other = SupplierAddressFactory(supplier=supplier, address_type=supplier_address.address_type)
    with pytest.raises(SupplierAddressDefaultConflictError):
        set_default_address(context=_ctx(actor, tenant), supplier=supplier, address=other)


def test_unset_default_address(actor, tenant, supplier, supplier_address):
    supplier_address.is_default = True
    supplier_address.save()
    updated = unset_default_address(context=_ctx(actor, tenant), supplier=supplier, address=supplier_address)
    assert updated.is_default is False


def test_delete_and_restore_address(actor, tenant, supplier_address):
    delete_address(context=_ctx(actor, supplier_address.tenant), address=supplier_address)
    supplier_address.refresh_from_db()
    assert supplier_address.is_deleted is True
    restored = restore_address(context=_ctx(actor, supplier_address.tenant), address=supplier_address)
    assert restored.is_deleted is False


def test_get_default_address(actor, tenant, supplier, supplier_address):
    supplier_address.is_default = True
    supplier_address.save()
    found = get_default_address(context=_ctx(actor, tenant), supplier=supplier, address_type=supplier_address.address_type)
    assert found is not None
    assert found.pk == supplier_address.pk


def test_list_addresses(actor, tenant, supplier_address):
    results = list_addresses(context=_ctx(actor, supplier_address.tenant), supplier=supplier_address.supplier)
    assert any(a.pk == supplier_address.pk for a in results)


def test_get_address_raises_not_found(actor, tenant):
    with pytest.raises(SupplierAddressNotFoundError):
        get_address(context=_ctx(actor, tenant), address_id=999_999_999)
