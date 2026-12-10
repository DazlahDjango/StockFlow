# apps/suppliers/tests/services/test_category_services.py

import pytest

from apps.suppliers.exceptions import (
    SupplierCategoryDeleteProtectedError,
    SupplierCategoryHierarchyError,
    SupplierCategoryNotFoundError,
    SupplierCategorySlugConflictError,
)
from apps.suppliers.services.category import (
    create_category,
    delete_category,
    get_category,
    get_category_tree,
    list_categories,
    list_category_children,
    list_category_roots,
    move_category,
    restore_category,
    update_category,
)
from apps.suppliers.services.context import get_context

__all__ = [
    "test_create_category_persists",
    "test_create_category_rejects_duplicate_slug",
    "test_update_category",
    "test_move_category",
    "test_move_category_rejects_cycle",
    "test_delete_and_restore_category",
    "test_delete_category_blocked_by_children",
    "test_list_category_roots_and_children",
    "test_get_category_tree",
    "test_get_category_raises_not_found",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def test_create_category_persists(actor, tenant):
    category = create_category(context=_ctx(actor, tenant), payload={"name": "Hardware", "slug": "hardware"})
    assert category.pk is not None
    assert category.is_active is True


def test_create_category_rejects_duplicate_slug(actor, tenant):
    create_category(context=_ctx(actor, tenant), payload={"name": "Dup", "slug": "dup-slug"})
    with pytest.raises(SupplierCategorySlugConflictError):
        create_category(context=_ctx(actor, tenant), payload={"name": "Dup 2", "slug": "dup-slug"})


def test_update_category(actor, tenant, supplier_category):
    updated = update_category(context=_ctx(actor, tenant), category=supplier_category, payload={"name": "Renamed"})
    assert updated.name == "Renamed"


def test_move_category(actor, tenant, supplier_category):
    from apps.suppliers.tests.factories import SupplierCategoryFactory
    parent = SupplierCategoryFactory(tenant=tenant)
    moved = move_category(context=_ctx(actor, tenant), category=supplier_category, parent_id=str(parent.pk))
    assert moved.parent_id == parent.pk


def test_move_category_rejects_cycle(actor, tenant, supplier_category):
    from apps.suppliers.tests.factories import SupplierCategoryFactory
    child = SupplierCategoryFactory(tenant=tenant, parent=supplier_category)
    with pytest.raises(SupplierCategoryHierarchyError):
        move_category(context=_ctx(actor, tenant), category=supplier_category, parent_id=str(child.pk))


def test_delete_and_restore_category(actor, tenant, supplier_category):
    delete_category(context=_ctx(actor, tenant), category=supplier_category)
    supplier_category.refresh_from_db()
    assert supplier_category.is_deleted is True
    restored = restore_category(context=_ctx(actor, tenant), category=supplier_category)
    assert restored.is_deleted is False


def test_delete_category_blocked_by_children(actor, tenant, supplier_category):
    from apps.suppliers.tests.factories import SupplierCategoryFactory
    SupplierCategoryFactory(tenant=tenant, parent=supplier_category)
    with pytest.raises(SupplierCategoryDeleteProtectedError):
        delete_category(context=_ctx(actor, tenant), category=supplier_category)


def test_list_category_roots_and_children(actor, tenant):
    from apps.suppliers.tests.factories import SupplierCategoryFactory
    parent = SupplierCategoryFactory(tenant=tenant)
    child = SupplierCategoryFactory(tenant=tenant, parent=parent)
    context = _ctx(actor, tenant)
    roots = list_category_roots(context=context)
    assert any(r.pk == parent.pk for r in roots)
    children = list_category_children(context=context, parent=parent)
    assert any(c.pk == child.pk for c in children)


def test_get_category_tree(actor, tenant):
    from apps.suppliers.tests.factories import SupplierCategoryFactory
    parent = SupplierCategoryFactory(tenant=tenant)
    SupplierCategoryFactory(tenant=tenant, parent=parent)
    tree = get_category_tree(context=_ctx(actor, tenant))
    assert any(node["category"].pk == parent.pk for node in tree)


def test_get_category_raises_not_found(actor, tenant):
    with pytest.raises(SupplierCategoryNotFoundError):
        get_category(context=_ctx(actor, tenant), category_id=999_999_999)