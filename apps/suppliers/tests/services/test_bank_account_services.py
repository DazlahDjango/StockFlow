# apps/suppliers/tests/services/test_bank_account_services.py

import pytest

from apps.suppliers.exceptions import (
    SupplierBankAccountNotFoundError,
    SupplierBankAccountPrimaryConflictError,
)
from apps.suppliers.services.bank_account import (
    create_bank_account,
    delete_bank_account,
    get_bank_account,
    list_bank_accounts,
    restore_bank_account,
    reveal_sensitive_bank_fields,
    serialize_masked_bank_account,
    set_primary_bank_account,
    unset_primary_bank_account,
    update_bank_account,
    verify_bank_account,
)
from apps.suppliers.services.context import get_context

__all__ = [
    "test_create_bank_account_persists",
    "test_update_bank_account",
    "test_set_primary_bank_account",
    "test_set_primary_rejects_conflict",
    "test_unset_primary",
    "test_verify_bank_account",
    "test_delete_and_restore_bank_account",
    "test_list_bank_accounts",
    "test_reveal_sensitive_bank_fields",
    "test_serialize_masked_bank_account",
    "test_get_bank_account_raises_not_found",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def test_create_bank_account_persists(actor, tenant, supplier):
    account = create_bank_account(
        context=_ctx(actor, tenant),
        supplier=supplier,
        payload={
            "account_name": "Ops Account",
            "account_holder": "Vendor Ltd.",
            "account_number": "9999000011112222",
            "currency": "KES",
        },
    )
    assert account.pk is not None


def test_update_bank_account(actor, tenant, supplier_bank_account):
    updated = update_bank_account(
        context=_ctx(actor, supplier_bank_account.tenant),
        account=supplier_bank_account,
        payload={"bank_name": "New Bank"},
    )
    assert updated.bank_name == "New Bank"


def test_set_primary_bank_account(actor, tenant, supplier, supplier_bank_account):
    updated = set_primary_bank_account(context=_ctx(actor, tenant), supplier=supplier, account=supplier_bank_account)
    assert updated.is_primary is True


def test_set_primary_rejects_conflict(actor, tenant, supplier, supplier_bank_account):
    from apps.suppliers.tests.factories import SupplierBankAccountFactory
    supplier_bank_account.is_primary = True
    supplier_bank_account.save()
    other = SupplierBankAccountFactory(supplier=supplier)
    with pytest.raises(SupplierBankAccountPrimaryConflictError):
        set_primary_bank_account(context=_ctx(actor, tenant), supplier=supplier, account=other)


def test_unset_primary(actor, tenant, supplier, supplier_bank_account):
    supplier_bank_account.is_primary = True
    supplier_bank_account.save()
    updated = unset_primary_bank_account(context=_ctx(actor, tenant), supplier=supplier, account=supplier_bank_account)
    assert updated.is_primary is False


def test_verify_bank_account(actor, tenant, supplier_bank_account):
    verified = verify_bank_account(context=_ctx(actor, supplier_bank_account.tenant), account=supplier_bank_account)
    assert verified.is_verified is True


def test_delete_and_restore_bank_account(actor, tenant, supplier_bank_account):
    delete_bank_account(context=_ctx(actor, supplier_bank_account.tenant), account=supplier_bank_account)
    supplier_bank_account.refresh_from_db()
    assert supplier_bank_account.is_deleted is True
    restored = restore_bank_account(context=_ctx(actor, supplier_bank_account.tenant), account=supplier_bank_account)
    assert restored.is_deleted is False


def test_list_bank_accounts(actor, tenant, supplier_bank_account):
    results = list_bank_accounts(context=_ctx(actor, supplier_bank_account.tenant), supplier=supplier_bank_account.supplier)
    assert any(a.pk == supplier_bank_account.pk for a in results)


def test_reveal_sensitive_bank_fields(actor, tenant, supplier_bank_account):
    payload = reveal_sensitive_bank_fields(context=_ctx(actor, tenant), account=supplier_bank_account)
    assert payload["account_number"] == supplier_bank_account.account_number


def test_serialize_masked_bank_account(actor, tenant, supplier_bank_account):
    payload = serialize_masked_bank_account(context=_ctx(actor, tenant), account=supplier_bank_account)
    assert payload["account_number"].startswith("*")


def test_get_bank_account_raises_not_found(actor, tenant):
    with pytest.raises(SupplierBankAccountNotFoundError):
        get_bank_account(context=_ctx(actor, tenant), account_id=999_999_999)