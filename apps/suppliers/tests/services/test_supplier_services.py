# apps/suppliers/tests/services/test_supplier_services.py

import pytest

from apps.suppliers.constants import SupplierAuditAction, SupplierStatus
from apps.suppliers.exceptions import (
    SupplierCodeConflictError,
    SupplierNameConflictError,
    SupplierNotFoundError,
    SupplierSlugConflictError,
    SupplierStateTransitionError,
    SupplierValidationError,
)
from apps.suppliers.models import Supplier
from apps.suppliers.services.context import get_context
from apps.suppliers.services.supplier import (
    add_supplier_capability,
    add_supplier_tag,
    archive_supplier_record,
    bulk_update_suppliers,
    create_supplier,
    delete_supplier,
    get_supplier,
    link_supplier_categories,
    list_suppliers,
    lookup_suppliers,
    remove_supplier_capability,
    remove_supplier_tag,
    restore_supplier_record,
    search_suppliers,
    set_preferred_supplier,
    set_supplier_metadata,
    soft_delete_supplier,
    supplier_exists,
    supplier_summary,
    unlink_supplier_categories,
    unset_preferred_supplier,
    update_supplier,
    update_supplier_status,
)
from apps.suppliers.tests.factories import SupplierCategoryFactory

__all__ = [
    "test_create_supplier_persists_and_audits",
    "test_create_supplier_rejects_duplicate_code",
    "test_create_supplier_rejects_duplicate_name",
    "test_create_supplier_rejects_duplicate_slug",
    "test_create_supplier_with_categories",
    "test_update_supplier_persists_changes",
    "test_update_supplier_rejects_invalid_state",
    "test_bulk_update_suppliers_applies_all",
    "test_update_supplier_status_transition",
    "test_update_supplier_status_rejects_invalid_transition",
    "test_soft_delete_and_restore_supplier",
    "test_delete_supplier_blocks_when_dependents_exist",
    "test_set_and_unset_preferred_supplier",
    "test_capability_add_and_remove",
    "test_tag_add_and_remove",
    "test_set_supplier_metadata",
    "test_link_and_unlink_categories",
    "test_get_supplier_raises_not_found",
    "test_list_suppliers_with_filters",
    "test_search_suppliers",
    "test_lookup_suppliers",
    "test_supplier_exists_by_code_and_name",
    "test_supplier_summary_returns_counts",
    "test_archive_supplier_record",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def test_create_supplier_persists_and_audits(actor, tenant):
    from apps.common.models import AuditEvent
    context = _ctx(actor, tenant)
    supplier = create_supplier(
        context=context,
        payload={"name": "Service Supplier A", "code": "SVC-A-001", "slug": "service-supplier-a"},
    )
    assert supplier.pk is not None
    assert supplier.name == "Service Supplier A"
    assert supplier.code == "SVC-A-001"
    assert supplier.status == SupplierStatus.DRAFT
    assert AuditEvent.objects.filter(tenant=tenant, target_type="supplier.supplier", target_id=str(supplier.pk)).exists()


def test_create_supplier_rejects_duplicate_code(actor, tenant, supplier):
    context = _ctx(actor, tenant)
    with pytest.raises(SupplierCodeConflictError):
        create_supplier(context=context, payload={"name": "Dup Code", "code": supplier.code, "slug": "dup-code"})


def test_create_supplier_rejects_duplicate_name(actor, tenant, supplier):
    context = _ctx(actor, tenant)
    with pytest.raises(SupplierNameConflictError):
        create_supplier(context=context, payload={"name": supplier.name, "code": "NEW-CODE", "slug": "new-slug"})


def test_create_supplier_rejects_duplicate_slug(actor, tenant, supplier):
    context = _ctx(actor, tenant)
    with pytest.raises(SupplierSlugConflictError):
        create_supplier(context=context, payload={"name": "New Name", "code": "NEW-CODE", "slug": supplier.slug})


def test_create_supplier_with_categories(actor, tenant):
    category = SupplierCategoryFactory(tenant=tenant)
    context = _ctx(actor, tenant)
    supplier = create_supplier(
        context=context,
        payload={"name": "Cat Supplier", "code": "CAT-001", "slug": "cat-supplier", "category_ids": [str(category.pk)]},
    )
    assert supplier.categories.filter(pk=category.pk).exists()


def test_update_supplier_persists_changes(actor, tenant, supplier):
    context = _ctx(actor, tenant)
    updated = update_supplier(context=context, supplier=supplier, payload={"name": "Updated Name"})
    updated.refresh_from_db()
    assert updated.name == "Updated Name"


def test_update_supplier_rejects_invalid_state(actor, tenant, supplier):
    from apps.suppliers.exceptions import SupplierArchivedError
    supplier.status = SupplierStatus.ARCHIVED
    supplier.save()
    context = _ctx(actor, tenant)
    with pytest.raises(SupplierArchivedError):
        update_supplier(context=context, supplier=supplier, payload={"name": "Wont Apply"})


def test_bulk_update_suppliers_applies_all(actor, tenant):
    s1 = create_supplier(context=_ctx(actor, tenant), payload={"name": "Bulk A", "code": "BLK-A", "slug": "bulk-a"})
    s2 = create_supplier(context=_ctx(actor, tenant), payload={"name": "Bulk B", "code": "BLK-B", "slug": "bulk-b"})
    results = bulk_update_suppliers(
        context=_ctx(actor, tenant),
        updates=[
            {"id": str(s1.pk), "risk_level": "medium"},
            {"id": str(s2.pk), "risk_level": "high"},
        ],
    )
    assert len(results) == 2
    assert results[0].risk_level == "medium"
    assert results[1].risk_level == "high"


def test_update_supplier_status_transition(actor, tenant, supplier):
    context = _ctx(actor, tenant)
    supplier = update_supplier_status(context=context, supplier=supplier, target_status=SupplierStatus.ACTIVE)
    assert supplier.status == SupplierStatus.ACTIVE
    assert supplier.activated_at is not None


def test_update_supplier_status_rejects_invalid_transition(actor, tenant, supplier):
    context = _ctx(actor, tenant)
    with pytest.raises(SupplierStateTransitionError):
         update_supplier_status(context=context, supplier=supplier, target_status=SupplierStatus.BLOCKED)


def test_soft_delete_and_restore_supplier(actor, tenant, supplier):
    context = _ctx(actor, tenant)
    soft_delete_supplier(context=context, supplier=supplier)
    supplier.refresh_from_db()
    assert supplier.is_deleted is True
    restored = restore_supplier_record(context=context, supplier=supplier)
    assert restored.is_deleted is False


def test_delete_supplier_blocks_when_dependents_exist(actor, tenant, supplier, supplier_contact):
    from apps.suppliers.exceptions import SupplierDeleteProtectedError
    context = _ctx(actor, tenant)
    with pytest.raises(SupplierDeleteProtectedError):
        delete_supplier(context=context, supplier=supplier)


def test_set_and_unset_preferred_supplier(actor, tenant, supplier):
    context = _ctx(actor, tenant)
    supplier = set_preferred_supplier(context=context, supplier=supplier)
    assert supplier.is_preferred is True
    supplier = unset_preferred_supplier(context=context, supplier=supplier)
    assert supplier.is_preferred is False


def test_capability_add_and_remove(actor, tenant, supplier):
    context = _ctx(actor, tenant)
    supplier = add_supplier_capability(context=context, supplier=supplier, capability="import")
    assert "import" in supplier.capabilities
    supplier = remove_supplier_capability(context=context, supplier=supplier, capability="import")
    assert "import" not in supplier.capabilities


def test_tag_add_and_remove(actor, tenant, supplier):
    context = _ctx(actor, tenant)
    supplier = add_supplier_tag(context=context, supplier=supplier, tag="vip")
    assert "vip" in supplier.tags
    supplier = remove_supplier_tag(context=context, supplier=supplier, tag="vip")
    assert "vip" not in supplier.tags


def test_set_supplier_metadata(actor, tenant, supplier):
    context = _ctx(actor, tenant)
    supplier = set_supplier_metadata(context=context, supplier=supplier, metadata_payload={"region": "east"})
    assert supplier.custom_fields == {"region": "east"}


def test_link_and_unlink_categories(actor, tenant, supplier):
    category = SupplierCategoryFactory(tenant=tenant)
    context = _ctx(actor, tenant)
    link_supplier_categories(context=context, supplier=supplier, category_ids=[str(category.pk)])
    assert supplier.categories.filter(pk=category.pk).exists()
    unlink_supplier_categories(context=context, supplier=supplier, category_ids=[str(category.pk)])
    assert not supplier.categories.filter(pk=category.pk).exists()


def test_get_supplier_raises_not_found(actor, tenant):
    context = _ctx(actor, tenant)
    with pytest.raises(SupplierNotFoundError):
        get_supplier(context=context, supplier_id=999_999_999)


def test_list_suppliers_with_filters(actor, tenant, supplier):
    context = _ctx(actor, tenant)
    page = list_suppliers(context=context)
    assert page.paginator.count >= 1


def test_search_suppliers(actor, tenant):
    context = _ctx(actor, tenant)
    create_supplier(context=context, payload={"name": "Zenith Vendor", "code": "ZEN-001", "slug": "zenith-vendor"})
    results = search_suppliers(context=context, term="Zenith")
    assert any(s.name == "Zenith Vendor" for s in results)


def test_lookup_suppliers(actor, tenant, supplier):
    supplier.status = SupplierStatus.ACTIVE
    supplier.save()
    context = _ctx(actor, tenant)
    results = lookup_suppliers(context=context)
    assert any(r.pk == supplier.pk for r in results)


def test_supplier_exists_by_code_and_name(actor, tenant, supplier):
    context = _ctx(actor, tenant)
    assert supplier_exists(context=context, code=supplier.code) is True
    assert supplier_exists(context=context, name=supplier.name) is True


def test_supplier_summary_returns_counts(actor, tenant, supplier, supplier_contact):
    context = _ctx(actor, tenant)
    summary = supplier_summary(context=context, supplier_id=supplier.pk)
    assert summary["id"] == str(supplier.pk)
    assert summary["contact_count"] == 1


def test_archive_supplier_record(actor, tenant, supplier):
    context = _ctx(actor, tenant)
    archived = archive_supplier_record(context=context, supplier=supplier)
    assert archived.status == SupplierStatus.ARCHIVED