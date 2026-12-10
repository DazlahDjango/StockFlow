# apps/suppliers/tests/test_smoke.py

from apps.suppliers.models import (
    Supplier,
    SupplierAddress,
    SupplierBankAccount,
    SupplierCategory,
    SupplierContact,
    SupplierDocument,
    SupplierNote,
    SupplierQuota,
    SupplierSetting,
)

__all__ = [
    "test_supplier_factory",
    "test_supplier_contact_factory",
    "test_supplier_address_factory",
    "test_supplier_document_factory",
    "test_supplier_category_factory",
    "test_supplier_bank_account_factory",
    "test_supplier_note_factory",
    "test_supplier_setting_factory",
    "test_supplier_quota_factory",
    "test_two_tenants_isolated",
    "test_tenant_scoped_managers_fail_closed",
]


def test_supplier_factory(supplier):
    assert supplier.pk is not None
    assert supplier.tenant_id is not None
    assert supplier.is_deleted is False
    assert supplier.status == "draft"
    assert supplier.code.startswith("SUP-")


def test_supplier_contact_factory(supplier_contact, supplier):
    assert supplier_contact.pk is not None
    assert supplier_contact.supplier_id == supplier.pk
    assert supplier_contact.tenant_id == supplier.tenant_id


def test_supplier_address_factory(supplier_address, supplier):
    assert supplier_address.pk is not None
    assert supplier_address.supplier_id == supplier.pk
    assert supplier_address.country == "KE"


def test_supplier_document_factory(supplier_document, supplier):
    assert supplier_document.pk is not None
    assert supplier_document.supplier_id == supplier.pk
    assert supplier_document.status == "pending"
    assert supplier_document.size_bytes > 0


def test_supplier_category_factory(supplier_category, tenant):
    assert supplier_category.pk is not None
    assert supplier_category.tenant_id == tenant.pk
    assert supplier_category.is_active is True


def test_supplier_bank_account_factory(supplier_bank_account, supplier):
    assert supplier_bank_account.pk is not None
    assert supplier_bank_account.supplier_id == supplier.pk
    assert supplier_bank_account.is_primary is False
    assert supplier_bank_account.is_verified is False


def test_supplier_note_factory(supplier_note, supplier):
    assert supplier_note.pk is not None
    assert supplier_note.supplier_id == supplier.pk
    assert supplier_note.visibility == "internal"


def test_supplier_setting_factory(supplier_setting, tenant):
    assert supplier_setting.pk is not None
    assert supplier_setting.tenant_id == tenant.pk
    assert supplier_setting.is_enabled is True


def test_supplier_quota_factory(supplier_quota, tenant):
    assert supplier_quota.pk is not None
    assert supplier_quota.tenant_id == tenant.pk
    assert supplier_quota.used == 0


def test_two_tenants_isolated(two_tenants):
    tenant_a, tenant_b = two_tenants
    assert tenant_a.pk != tenant_b.pk
    assert Supplier.objects.for_tenant(tenant_a).count() == 0
    assert SupplierContact.objects.for_tenant(tenant_a).count() == 0
    assert SupplierAddress.objects.for_tenant(tenant_a).count() == 0
    assert SupplierDocument.objects.for_tenant(tenant_a).count() == 0
    assert SupplierCategory.objects.for_tenant(tenant_a).count() == 0
    assert SupplierBankAccount.objects.for_tenant(tenant_a).count() == 0
    assert SupplierNote.objects.for_tenant(tenant_a).count() == 0
    assert SupplierSetting.objects.for_tenant(tenant_a).count() == 0
    assert SupplierQuota.objects.for_tenant(tenant_a).count() == 0


def test_tenant_scoped_managers_fail_closed(supplier):
    assert Supplier.objects.for_tenant(None).count() == 0
    assert SupplierContact.objects.for_tenant(None).count() == 0
    assert SupplierAddress.objects.for_tenant(None).count() == 0
    assert SupplierDocument.objects.for_tenant(None).count() == 0
    assert SupplierCategory.objects.for_tenant(None).count() == 0
    assert SupplierBankAccount.objects.for_tenant(None).count() == 0
    assert SupplierNote.objects.for_tenant(None).count() == 0
    assert SupplierSetting.objects.for_tenant(None).count() == 0
    assert SupplierQuota.objects.for_tenant(None).count() == 0