# apps/suppliers/services/bank_account/sensitive.py

from apps.suppliers.exceptions import SupplierBankAccountSensitiveAccessDenied
from apps.suppliers.services.permissions import assert_bank_sensitive_access, assert_context
from apps.suppliers.validators import mask_sensitive_value

__all__ = ["reveal_sensitive_bank_fields", "serialize_masked_bank_account"]


_SENSITIVE_KEYS = ("account_number", "iban", "swift", "routing")


def reveal_sensitive_bank_fields(*, context, account):
    assert_context(context)
    assert_bank_sensitive_access(context)
    if account is None:
        raise SupplierBankAccountSensitiveAccessDenied(details={"reason": "account_missing"})
    return {
        "id": str(account.pk),
        "supplier_id": str(account.supplier_id),
        "account_number": account.account_number,
        "iban": account.iban,
        "swift": account.swift,
        "routing": account.routing,
        "is_verified": account.is_verified,
        "verified_at": account.verified_at.isoformat() if account.verified_at else None,
    }


def serialize_masked_bank_account(*, context, account):
    assert_context(context)
    if account is None:
        return None
    payload = {
        "id": str(account.pk),
        "supplier_id": str(account.supplier_id),
        "account_type": account.account_type,
        "account_name": account.account_name,
        "account_holder": account.account_holder,
        "bank_name": account.bank_name,
        "branch": account.branch,
        "currency": account.currency,
        "is_primary": account.is_primary,
        "is_verified": account.is_verified,
        "verified_at": account.verified_at.isoformat() if account.verified_at else None,
        "account_number": mask_sensitive_value(account.account_number),
        "iban": mask_sensitive_value(account.iban, visible=6) if account.iban else "",
        "swift": mask_sensitive_value(account.swift) if account.swift else "",
        "routing": mask_sensitive_value(account.routing) if account.routing else "",
    }
    if context.is_tenant_owner or context.is_tenant_admin or context.has_permission("supplier.bank_account.view_sensitive"):
        payload["_sensitive_available"] = True
    return payload