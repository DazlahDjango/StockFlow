# apps/suppliers/services/bank_account/write.py

from django.db import transaction
from django.utils import timezone

from apps.suppliers.constants import SupplierAuditAction, SupplierQuotaKey
from apps.suppliers.exceptions import (
    SupplierBankAccountNotFoundError,
    SupplierBankAccountVerificationError,
)
from apps.suppliers.models import SupplierBankAccount, SupplierQuota
from apps.suppliers.services.audit.supplier_audit import SupplierAudit
from apps.suppliers.services.bank_account.validate import (
    validate_bank_account_payload,
    validate_bank_account_primary_transition,
    validate_bank_account_quota,
)
from apps.suppliers.services.helpers import build_supplier_snapshot
from apps.suppliers.services.permissions import assert_can_update_supplier, assert_supplier_mutable

__all__ = [
    "create_bank_account",
    "delete_bank_account",
    "restore_bank_account",
    "set_primary_bank_account",
    "unset_primary_bank_account",
    "update_bank_account",
    "verify_bank_account",
]


@transaction.atomic
def create_bank_account(*, context, supplier, payload, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    validate_bank_account_quota(tenant=context.tenant, supplier=supplier)
    data = validate_bank_account_payload(tenant=context.tenant, supplier=supplier, payload=payload)
    make_primary = bool(data.pop("is_primary", False))
    account = SupplierBankAccount(
        tenant=context.tenant,
        supplier=supplier,
        created_by=getattr(context.actor, "user", None),
        updated_by=getattr(context.actor, "user", None),
        **{k: v for k, v in data.items() if hasattr(SupplierBankAccount, k)},
    )
    account.full_clean()
    account.save()
    SupplierQuota.objects.increment_usage(context.tenant, SupplierQuotaKey.MAX_BANK_ACCOUNTS_PER_SUPPLIER, 1)
    SupplierAudit.record_bank_account(
        bank_account=account,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.BANK_ACCOUNT_CREATED,
        metadata=metadata,
        request=request or context.request,
    )
    if make_primary:
        set_primary_bank_account(context=context, supplier=supplier, account=account, request=request, metadata=metadata)
    return account


@transaction.atomic
def update_bank_account(*, context, account, payload, request=None, metadata=None):
    assert_can_update_supplier(context)
    if account is None:
        raise SupplierBankAccountNotFoundError(details={"reason": "account_missing"})
    assert_supplier_mutable(account.supplier)
    before = build_supplier_snapshot(account)
    data = validate_bank_account_payload(tenant=context.tenant, supplier=account.supplier, payload=payload, instance=account)
    for field, value in data.items():
        if hasattr(account, field):
            setattr(account, field, value)
    account.updated_by = getattr(context.actor, "user", None)
    account.full_clean()
    account.save()
    SupplierAudit.record_bank_account(
        bank_account=account,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.BANK_ACCOUNT_UPDATED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return account


@transaction.atomic
def delete_bank_account(*, context, account, request=None, metadata=None):
    assert_can_update_supplier(context)
    if account is None:
        raise SupplierBankAccountNotFoundError(details={"reason": "account_missing"})
    before = build_supplier_snapshot(account)
    account.soft_delete(by=getattr(context.actor, "user", None))
    SupplierQuota.objects.decrement_usage(context.tenant, SupplierQuotaKey.MAX_BANK_ACCOUNTS_PER_SUPPLIER, 1)
    SupplierAudit.record_bank_account(
        bank_account=account,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.BANK_ACCOUNT_DELETED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return account


@transaction.atomic
def restore_bank_account(*, context, account, request=None, metadata=None):
    assert_can_update_supplier(context)
    if account is None:
        raise SupplierBankAccountNotFoundError(details={"reason": "account_missing"})
    if not account.is_deleted:
        return account
    before = build_supplier_snapshot(account)
    account.restore()
    account.updated_by = getattr(context.actor, "user", None)
    account.save(update_fields=["updated_by", "updated_at"])
    SupplierQuota.objects.increment_usage(context.tenant, SupplierQuotaKey.MAX_BANK_ACCOUNTS_PER_SUPPLIER, 1)
    SupplierAudit.record_bank_account(
        bank_account=account,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.BANK_ACCOUNT_UPDATED,
        before=before,
        metadata={**(metadata or {}), "restored": True},
        request=request or context.request,
    )
    return account


@transaction.atomic
def set_primary_bank_account(*, context, supplier, account, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    if account is None:
        raise SupplierBankAccountNotFoundError(details={"reason": "account_missing"})
    validate_bank_account_primary_transition(tenant=context.tenant, supplier=supplier, account=account, make_primary=True)
    SupplierBankAccount.objects.for_tenant(context.tenant).active_for_supplier(supplier).primary().exclude(pk=account.pk).update(
        is_primary=False, updated_at=timezone.now(), updated_by=getattr(context.actor, "user", None)
    )
    before = build_supplier_snapshot(account)
    account.is_primary = True
    account.updated_by = getattr(context.actor, "user", None)
    account.save(update_fields=["is_primary", "updated_by", "updated_at"])
    SupplierAudit.record_bank_account(
        bank_account=account,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.BANK_ACCOUNT_UPDATED,
        before=before,
        metadata={**(metadata or {}), "is_primary": True},
        request=request or context.request,
    )
    return account


@transaction.atomic
def unset_primary_bank_account(*, context, supplier, account, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    if account is None:
        raise SupplierBankAccountNotFoundError(details={"reason": "account_missing"})
    before = build_supplier_snapshot(account)
    account.is_primary = False
    account.updated_by = getattr(context.actor, "user", None)
    account.save(update_fields=["is_primary", "updated_by", "updated_at"])
    SupplierAudit.record_bank_account(
        bank_account=account,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.BANK_ACCOUNT_UPDATED,
        before=before,
        metadata={**(metadata or {}), "is_primary": False},
        request=request or context.request,
    )
    return account


@transaction.atomic
def verify_bank_account(*, context, account, request=None, metadata=None):
    assert_can_update_supplier(context)
    if account is None:
        raise SupplierBankAccountNotFoundError(details={"reason": "account_missing"})
    if account.is_verified:
        return account
    if not account.account_number:
        raise SupplierBankAccountVerificationError(details={"reason": "account_number_missing"})
    before = build_supplier_snapshot(account)
    account.is_verified = True
    account.verified_at = timezone.now()
    account.verified_by = getattr(context.actor, "user", None)
    account.updated_by = getattr(context.actor, "user", None)
    account.save(update_fields=["is_verified", "verified_at", "verified_by", "updated_by", "updated_at"])
    SupplierAudit.record_bank_account(
        bank_account=account,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.BANK_ACCOUNT_VERIFIED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return account