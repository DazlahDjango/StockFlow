# apps/suppliers/tests/unit/test_querysets.py

__all__ = [
    "test_supplier_queryset_for_tenant_none_returns_empty",
    "test_supplier_queryset_active_filters_deleted",
    "test_supplier_queryset_purchasable",
    "test_supplier_queryset_blocked_and_archived",
    "test_supplier_queryset_search_suppliers",
    "test_supplier_contact_queryset_primary",
    "test_supplier_address_queryset_default_for_type",
    "test_supplier_document_queryset_pending",
    "test_supplier_bank_account_queryset_primary",
    "test_supplier_note_queryset_visibility",
]


def test_supplier_queryset_for_tenant_none_returns_empty(supplier):
    from apps.suppliers.models import Supplier
    assert Supplier.objects.for_tenant(None).count() == 0


def test_supplier_queryset_active_filters_deleted(supplier):
    from apps.suppliers.models import Supplier
    supplier.soft_delete()
    assert Supplier.objects.for_tenant(supplier.tenant).active().count() == 0


def test_supplier_queryset_purchasable(supplier):
    from apps.suppliers.constants import SupplierStatus
    from apps.suppliers.models import Supplier
    supplier.status = SupplierStatus.ACTIVE
    supplier.save()
    qs = Supplier.objects.for_tenant(supplier.tenant).purchasable()
    assert qs.filter(pk=supplier.pk).exists()
    supplier.is_blocked_for_procurement = True
    supplier.save()
    assert not Supplier.objects.for_tenant(supplier.tenant).purchasable().filter(pk=supplier.pk).exists()


def test_supplier_queryset_blocked_and_archived(supplier):
    from apps.suppliers.constants import SupplierStatus
    from apps.suppliers.models import Supplier
    supplier.status = SupplierStatus.BLOCKED
    supplier.save()
    assert Supplier.objects.for_tenant(supplier.tenant).blocked().filter(pk=supplier.pk).exists()
    supplier.status = SupplierStatus.ARCHIVED
    supplier.save()
    assert Supplier.objects.for_tenant(supplier.tenant).archived().filter(pk=supplier.pk).exists()


def test_supplier_queryset_search_suppliers(supplier):
    from apps.suppliers.models import Supplier
    supplier.name = "Unique Search Name"
    supplier.save()
    results = Supplier.objects.for_tenant(supplier.tenant).search_suppliers("Unique Search")
    assert results.filter(pk=supplier.pk).exists()


def test_supplier_contact_queryset_primary(supplier_contact):
    from apps.suppliers.models import SupplierContact
    supplier_contact.is_primary = True
    supplier_contact.save()
    primary = SupplierContact.objects.for_tenant(supplier_contact.tenant).for_supplier(supplier_contact.supplier).primary()
    assert primary.filter(pk=supplier_contact.pk).exists()


def test_supplier_address_queryset_default_for_type(supplier_address):
    from apps.suppliers.models import SupplierAddress
    supplier_address.is_default = True
    supplier_address.save()
    qs = SupplierAddress.objects.for_tenant(supplier_address.tenant).active_for_supplier(supplier_address.supplier).default_for_type(supplier_address.address_type)
    assert qs.filter(pk=supplier_address.pk).exists()


def test_supplier_document_queryset_pending(supplier_document):
    from apps.suppliers.models import SupplierDocument
    qs = SupplierDocument.objects.for_tenant(supplier_document.tenant).active_for_supplier(supplier_document.supplier).pending()
    assert qs.filter(pk=supplier_document.pk).exists()


def test_supplier_bank_account_queryset_primary(supplier_bank_account):
    from apps.suppliers.models import SupplierBankAccount
    supplier_bank_account.is_primary = True
    supplier_bank_account.save()
    qs = SupplierBankAccount.objects.for_tenant(supplier_bank_account.tenant).active_for_supplier(supplier_bank_account.supplier).primary()
    assert qs.filter(pk=supplier_bank_account.pk).exists()


def test_supplier_note_queryset_visibility(supplier_note):
    from apps.suppliers.constants import SupplierNoteVisibility
    from apps.suppliers.models import SupplierNote
    supplier_note.visibility = SupplierNoteVisibility.RESTRICTED
    supplier_note.save()
    qs = SupplierNote.objects.for_tenant(supplier_note.tenant).active_for_supplier(supplier_note.supplier).with_visibility(SupplierNoteVisibility.RESTRICTED)
    assert qs.filter(pk=supplier_note.pk).exists()