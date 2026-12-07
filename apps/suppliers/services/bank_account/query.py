# apps/suppliers/services/bank_account/query.py

from apps.suppliers.exceptions import SupplierBankAccountNotFoundError
from apps.suppliers.models import SupplierBankAccount
from apps.suppliers.services.permissions import assert_can_view_supplier

__all__ = [
    "get_bank_account",
    "get_primary_bank_account",
    "list_bank_accounts",
    "list_verified_bank_accounts",
    "search_bank_accounts",
]


def get_bank_account(*, context, account_id, include_deleted=False):
    assert_can_view_supplier(context)
    qs = SupplierBankAccount.objects.for_tenant(context.tenant)
    if not include_deleted:
        qs = qs.active()
    account = qs.filter(pk=account_id).first()
    if account is None:
        raise SupplierBankAccountNotFoundError(details={"account_id": str(account_id)})
    return account


def get_primary_bank_account(*, context, supplier):
    assert_can_view_supplier(context)
    if supplier is None:
        raise SupplierBankAccountNotFoundError(details={"reason": "supplier_required"})
    return SupplierBankAccount.objects.for_tenant(context.tenant).active_for_supplier(supplier).primary().first()


def list_bank_accounts(*, context, supplier, include_deleted=False):
    assert_can_view_supplier(context)
    if include_deleted:
        return SupplierBankAccount.objects.for_tenant(context.tenant).all_objects.filter(supplier=supplier).ordered()
    return SupplierBankAccount.objects.for_tenant(context.tenant).active_for_supplier(supplier).ordered()


def list_verified_bank_accounts(*, context, supplier):
    assert_can_view_supplier(context)
    return SupplierBankAccount.objects.for_tenant(context.tenant).active_for_supplier(supplier).verified().ordered()


def search_bank_accounts(*, context, supplier, term, limit=25):
    assert_can_view_supplier(context)
    qs = SupplierBankAccount.objects.for_tenant(context.tenant).active_for_supplier(supplier).search_bank_accounts(term)
    return list(qs[: max(int(limit or 25), 1)])