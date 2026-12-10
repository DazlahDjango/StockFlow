# apps/suppliers/tests/unit/test_supplier_model.py

import pytest
from django.core.exceptions import ValidationError

from apps.suppliers.constants import SupplierStatus, SupplierType
from apps.suppliers.models import Supplier

__all__ = [
    "test_supplier_defaults",
    "test_supplier_is_active_property",
    "test_supplier_is_blocked_property",
    "test_supplier_is_purchasable_property",
    "test_supplier_display_name",
    "test_supplier_code_unique_per_tenant",
    "test_supplier_slug_unique_per_tenant",
    "test_supplier_clean_normalizes_code",
    "test_supplier_clean_rejects_invalid_name",
]


def test_supplier_defaults(supplier):
    assert supplier.status == SupplierStatus.DRAFT
    assert supplier.type == SupplierType.DISTRIBUTOR
    assert supplier.currency == "KES"
    assert supplier.country == "KE"
    assert supplier.is_preferred is False
    assert supplier.is_blocked_for_procurement is False


def test_supplier_is_active_property(supplier):
    assert supplier.is_active is False
    supplier.status = SupplierStatus.ACTIVE
    assert supplier.is_active is True


def test_supplier_is_blocked_property(supplier):
    supplier.status = SupplierStatus.BLOCKED
    assert supplier.is_blocked is True
    supplier.status = SupplierStatus.ACTIVE
    supplier.is_blocked_for_procurement = True
    assert supplier.is_blocked is True


def test_supplier_is_purchasable_property(supplier):
    supplier.status = SupplierStatus.ACTIVE
    assert supplier.is_purchasable is True
    supplier.is_blocked_for_procurement = True
    assert supplier.is_purchasable is False


def test_supplier_display_name(supplier):
    assert supplier.display_name == supplier.legal_name
    supplier.legal_name = ""
    assert supplier.display_name == supplier.name


def test_supplier_code_unique_per_tenant(supplier):
    from apps.suppliers.tests.factories import SupplierFactory
    from django.db import IntegrityError
    with pytest.raises(IntegrityError):
        SupplierFactory(tenant=supplier.tenant, code=supplier.code)


def test_supplier_slug_unique_per_tenant(supplier):
    from apps.suppliers.tests.factories import SupplierFactory
    from django.db import IntegrityError
    with pytest.raises(IntegrityError):
        SupplierFactory(tenant=supplier.tenant, slug=supplier.slug)


def test_supplier_clean_normalizes_code(supplier):
    supplier.code = "sup-00001"
    supplier.full_clean()
    assert supplier.code == "SUP-00001"


def test_supplier_clean_rejects_invalid_name(supplier):
    supplier.name = "!"
    with pytest.raises(ValidationError):
        supplier.full_clean()