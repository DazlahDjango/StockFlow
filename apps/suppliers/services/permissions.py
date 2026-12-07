# apps/suppliers/services/permissions.py

from apps.suppliers.access.assertions import SupplierAssertions
from apps.suppliers.exceptions import (
    SupplierBankAccountSensitiveAccessDenied,
    SupplierPermissionDenied,
    SupplierValidationError,
)

__all__ = [
    "assert_bank_sensitive_access",
    "assert_can_create_supplier",
    "assert_can_delete_supplier",
    "assert_can_export",
    "assert_can_import",
    "assert_can_manage_categories",
    "assert_can_manage_settings",
    "assert_can_manage_quotas",
    "assert_can_update_supplier",
    "assert_can_view_supplier",
    "assert_context",
    "assert_export_allowed",
    "assert_import_allowed",
    "assert_same_tenant",
    "assert_supplier_active",
    "assert_supplier_mutable",
    "assert_supplier_not_blocked",
    "assert_supplier_not_deleted",
    "assert_supplier_purchasable",
    "assert_supplier_status_transition",
]


def assert_context(context):
    if context is None or context.actor is None or context.tenant is None:
        raise SupplierPermissionDenied(details={"reason": "context_missing"})
    return context


def assert_same_tenant(context, tenant_id):
    assert_context(context)
    actor_tenant_id = getattr(context.actor, "tenant_id", None)
    if actor_tenant_id is None:
        raise SupplierPermissionDenied(details={"reason": "actor_tenant_missing"})
    if str(actor_tenant_id) != str(tenant_id):
        raise SupplierPermissionDenied(details={"reason": "tenant_mismatch", "target_tenant_id": str(tenant_id)})
    return context


def assert_can_view_supplier(context):
    assert_context(context)
    context.require_permission("supplier.supplier.view")
    return context


def assert_can_create_supplier(context):
    assert_context(context)
    context.require_permission("supplier.supplier.create")
    return context


def assert_can_update_supplier(context):
    assert_context(context)
    context.require_permission("supplier.supplier.update")
    return context


def assert_can_delete_supplier(context):
    assert_context(context)
    context.require_permission("supplier.supplier.delete")
    return context


def assert_can_manage_categories(context):
    assert_context(context)
    context.require_permission("supplier.category.view")
    return context


def assert_can_manage_settings(context):
    assert_context(context)
    context.require_permission("supplier.setting.manage")
    return context


def assert_can_manage_quotas(context):
    assert_context(context)
    context.require_permission("supplier.quota.manage")
    return context


def assert_can_export(context):
    assert_context(context)
    context.require_permission("supplier.export")
    return context


def assert_can_import(context):
    assert_context(context)
    context.require_permission("supplier.import")
    return context


def assert_export_allowed(context):
    assert_context(context)
    SupplierAssertions.assert_supplier_export_allowed(context.actor)
    return context


def assert_import_allowed(context):
    assert_context(context)
    SupplierAssertions.assert_supplier_import_allowed(context.actor)
    return context


def assert_supplier_mutable(supplier):
    SupplierAssertions.assert_supplier_mutable(supplier)
    return supplier


def assert_supplier_active(supplier):
    SupplierAssertions.assert_supplier_active(supplier)
    return supplier


def assert_supplier_purchasable(supplier):
    SupplierAssertions.assert_supplier_purchasable(supplier)
    return supplier


def assert_supplier_not_blocked(supplier):
    SupplierAssertions.assert_supplier_not_blocked(supplier)
    return supplier


def assert_supplier_not_deleted(supplier):
    SupplierAssertions.assert_supplier_not_deleted(supplier)
    return supplier


def assert_supplier_status_transition(supplier, target_status):
    SupplierAssertions.assert_status_transition(supplier, target_status)
    return supplier


def assert_bank_sensitive_access(context):
    assert_context(context)
    try:
        SupplierAssertions.assert_bank_account_sensitive_access(context.actor)
    except SupplierPermissionDenied:
        raise SupplierBankAccountSensitiveAccessDenied()
    return context