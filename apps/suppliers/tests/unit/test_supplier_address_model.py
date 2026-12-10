# apps/suppliers/tests/unit/test_supplier_address_model.py

from apps.suppliers.constants import SupplierAddressType

__all__ = [
    "test_address_defaults",
    "test_address_formatted",
    "test_address_default_per_type_constraint_enforced",
]


def test_address_defaults(supplier_address):
    assert supplier_address.address_type == SupplierAddressType.BILLING
    assert supplier_address.is_default is False
    assert supplier_address.country == "KE"


def test_address_formatted(supplier_address):
    assert supplier_address.city in supplier_address.formatted
    assert supplier_address.country in supplier_address.formatted


def test_address_default_per_type_constraint_enforced(supplier_address):
    import pytest
    from django.db import IntegrityError, transaction
    from apps.suppliers.tests.factories import SupplierAddressFactory

    supplier_address.is_default = True
    supplier_address.save()

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            SupplierAddressFactory(
                supplier=supplier_address.supplier,
                address_type=supplier_address.address_type,
                is_default=True,
            )