# apps/suppliers/tests/unit/test_supplier_contact_model.py

import pytest
from django.core.exceptions import ValidationError

from apps.suppliers.constants import SupplierContactRole

__all__ = [
    "test_contact_defaults",
    "test_contact_display_name",
    "test_contact_rejects_short_name",
    "test_contact_role_default",
]


def test_contact_defaults(supplier_contact):
    assert supplier_contact.is_primary is False
    assert supplier_contact.receives_notifications is False
    assert supplier_contact.role == SupplierContactRole.SALES


def test_contact_display_name(supplier_contact):
    supplier_contact.title = "Buyer"
    assert supplier_contact.display_name == f"{supplier_contact.name} (Buyer)"
    supplier_contact.title = ""
    assert supplier_contact.display_name == supplier_contact.name


def test_contact_rejects_short_name(supplier_contact):
    supplier_contact.name = "A"
    with pytest.raises(ValidationError):
        supplier_contact.full_clean()


def test_contact_role_default(supplier_contact):
    from apps.suppliers.tests.factories import SupplierContactFactory
    fresh = SupplierContactFactory(supplier=supplier_contact.supplier)
    assert fresh.role == SupplierContactRole.SALES