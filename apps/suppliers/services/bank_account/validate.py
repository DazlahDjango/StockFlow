# apps/suppliers/services/bank_account/validate.py

from apps.suppliers.constants import SupplierQuotaKey
from apps.suppliers.exceptions import (
    SupplierBankAccountConflictError,
    SupplierBankAccountNotFoundError,
    SupplierBankAccountPrimaryConflictError,
    SupplierQuotaExceededError,
    SupplierValidationError,
)
from apps.suppliers.models import SupplierBankAccount, SupplierQuota
from apps.suppliers.validators import (
    validate_bank_account_holder,
    validate_bank_account_name,
    validate_bank_account_number,
    validate_bank_branch,
    validate_bank_currency,
    validate_bank_iban,
    validate_bank_name,
    validate_bank_routing,
    validate_bank_swift,
)

__all__ = [
    "ensure_bank_account_number_unique",
    "validate_bank_account_payload",
    "validate_bank_account_primary_transition",
    "validate_bank_account_quota",
]


def validate_bank_account_quota(*, tenant, supplier):
    if supplier is None:
        raise SupplierValidationError(details={"reason": "supplier_required"})
    if not SupplierQuota.objects.has_capacity(tenant, SupplierQuotaKey.MAX_BANK_ACCOUNTS_PER_SUPPLIER, increment=1):
        raise SupplierQuotaExceededError(details={"key": SupplierQuotaKey.MAX_BANK_ACCOUNTS_PER_SUPPLIER, "supplier_id": str(supplier.pk)})
    return True


def ensure_bank_account_number_unique(*, tenant, supplier, account_number, exclude_id=None):
    if not account_number:
        return None
    cleaned = validate_bank_account_number(account_number)
    qs = SupplierBankAccount.objects.for_tenant(tenant).active().filter(account_number=cleaned)
    if supplier is not None:
        qs = qs.for_supplier(supplier)
    if exclude_id is not None:
        qs = qs.exclude(pk=exclude_id)
    if qs.exists():
        raise SupplierBankAccountConflictError(details={"reason": "duplicate_account_number", "supplier_id": str(supplier.pk) if supplier else None})
    return cleaned


def validate_bank_account_payload(*, tenant, supplier, payload, instance=None):
    data = dict(payload or {})
    data["account_name"] = validate_bank_account_name(data.get("account_name") or getattr(instance, "account_name", ""))
    data["account_holder"] = validate_bank_account_holder(data.get("account_holder") or getattr(instance, "account_holder", ""))
    data["account_number"] = ensure_bank_account_number_unique(
        tenant=tenant,
        supplier=supplier,
        account_number=data.get("account_number") or getattr(instance, "account_number", ""),
        exclude_id=getattr(instance, "pk", None),
    )
    data["bank_name"] = validate_bank_name(data.get("bank_name") or getattr(instance, "bank_name", "") or "")
    data["branch"] = validate_bank_branch(data.get("branch") or getattr(instance, "branch", "") or "")
    data["swift"] = validate_bank_swift(data.get("swift") or getattr(instance, "swift", "") or "")
    data["iban"] = validate_bank_iban(data.get("iban") or getattr(instance, "iban", "") or "")
    data["routing"] = validate_bank_routing(data.get("routing") or getattr(instance, "routing", "") or "")
    data["currency"] = validate_bank_currency(data.get("currency") or getattr(instance, "currency", ""))
    return data


def validate_bank_account_primary_transition(*, tenant, supplier, account, make_primary):
    if supplier is None:
        raise SupplierBankAccountNotFoundError(details={"reason": "supplier_required"})
    if account is None:
        raise SupplierBankAccountNotFoundError(details={"reason": "account_required"})
    if account.supplier_id != supplier.pk:
        raise SupplierBankAccountConflictError(details={"reason": "supplier_mismatch"})
    if not make_primary:
        return True
    existing = SupplierBankAccount.objects.for_tenant(tenant).active_for_supplier(supplier).primary().exclude(pk=account.pk)
    if existing.exists():
        raise SupplierBankAccountPrimaryConflictError(details={"supplier_id": str(supplier.pk)})
    return True