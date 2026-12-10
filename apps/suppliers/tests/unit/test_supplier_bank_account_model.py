# apps/suppliers/tests/unit/test_supplier_bank_account_model.py

from apps.suppliers.constants import SupplierBankAccountType

__all__ = [
    "test_bank_account_defaults",
    "test_bank_account_masked_number",
    "test_bank_account_primary_constraint_enforced",
]


def test_bank_account_defaults(supplier_bank_account):
    assert supplier_bank_account.account_type == SupplierBankAccountType.BANK
    assert supplier_bank_account.is_primary is False
    assert supplier_bank_account.is_verified is False


def test_bank_account_masked_number(supplier_bank_account):
    masked = supplier_bank_account.masked_number
    assert masked
    assert supplier_bank_account.account_number.endswith(masked[-4:])


def test_bank_account_primary_constraint_enforced(supplier_bank_account):
    import pytest
    from django.db import IntegrityError, transaction
    from apps.suppliers.tests.factories import SupplierBankAccountFactory

    supplier_bank_account.is_primary = True
    supplier_bank_account.save()

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            SupplierBankAccountFactory(supplier=supplier_bank_account.supplier, is_primary=True)