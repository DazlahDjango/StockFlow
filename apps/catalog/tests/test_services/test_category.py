# apps/catalog/tests/test_services/test_category.py

import pytest

from apps.catalog.constants import CatalogStatus
from apps.catalog.exceptions import (
    CategoryCycleError,
    CategoryHasChildrenError,
    CategoryHasProductsError,
    CategoryNotFoundError,
    CatalogPermissionDenied,
    SlugAlreadyExistsError,
)
from apps.catalog.models import Category
from apps.catalog.services import ArchivingService, CategoryService, SoftDeleteService


def test_create_category(actor, tenant):
    category = CategoryService.create_category(
        actor=actor,
        tenant=tenant,
        payload={"name": "Electronics", "description": "Devices"},
    )
    assert category.pk is not None
    assert category.slug == "electronics"
    assert category.depth == 0
    assert category.status == CatalogStatus.DRAFT


def test_create_category_with_parent(actor, tenant, category):
    child = CategoryService.create_category(actor=actor, tenant=tenant, payload={"name": "Phones", "parent": category})
    assert child.parent_id == category.pk
    assert child.depth == 1
    assert child.path.startswith(category.path)


def test_create_category_duplicate_slug_raises(actor, tenant, category):
    with pytest.raises(SlugAlreadyExistsError):
        CategoryService.create_category(actor=actor, tenant=tenant, payload={"name": "Test", "slug": category.slug})


def test_create_category_cross_tenant_denied(actor, tenant, other_category):
    with pytest.raises(CatalogPermissionDenied):
        CategoryService.create_category(actor=actor, tenant=tenant, payload={"name": "X", "parent": other_category})


def test_update_category(actor, tenant, category):
    updated = CategoryService.update_category(
        actor=actor,
        tenant=tenant,
        category=category,
        payload={"name": "Renamed", "status": CatalogStatus.INACTIVE},
    )
    assert updated.name == "Renamed"
    assert updated.status == CatalogStatus.INACTIVE


def test_update_category_cycle_raises(actor, tenant, category):
    child = CategoryService.create_category(actor=actor, tenant=tenant, payload={"name": "Child", "parent": category})
    with pytest.raises(CategoryCycleError):
        CategoryService.update_category(actor=actor, tenant=tenant, category=category, payload={"parent": child})


def test_archive_category_with_children_raises(actor, tenant, category):
    CategoryService.create_category(actor=actor, tenant=tenant, payload={"name": "Child", "parent": category})
    with pytest.raises(CategoryHasChildrenError):
        ArchivingService.archive_category(actor=actor, tenant=tenant, category=category)


def test_archive_category_with_products_raises(actor, tenant, category, product):
    with pytest.raises(CategoryHasProductsError):
        ArchivingService.archive_category(actor=actor, tenant=tenant, category=category)


def test_soft_delete_category(actor, tenant):
    cat = CategoryService.create_category(actor=actor, tenant=tenant, payload={"name": "Disposable"})
    SoftDeleteService.soft_delete_category(actor=actor, tenant=tenant, category=cat)
    assert Category.objects.for_tenant(tenant).filter(pk=cat.pk).exists() is False
    assert Category.objects.all_objects().for_tenant(tenant).filter(pk=cat.pk, is_deleted=True).exists() is True


def test_restore_category(actor, tenant):
    cat = CategoryService.create_category(actor=actor, tenant=tenant, payload={"name": "Restorable"})
    SoftDeleteService.soft_delete_category(actor=actor, tenant=tenant, category=cat)
    restored = CategoryService.restore_category(actor=actor, tenant=tenant, category=Category.objects.all_objects().get(pk=cat.pk))
    assert restored.is_deleted is False


def test_get_category_not_found(actor, tenant):
    with pytest.raises(CategoryNotFoundError):
        CategoryService.get_category(actor=actor, tenant=tenant, category_id="00000000-0000-0000-0000-000000000000")


def test_list_categories_excludes_deleted(actor, tenant):
    cat = CategoryService.create_category(actor=actor, tenant=tenant, payload={"name": "Visible"})
    SoftDeleteService.soft_delete_category(actor=actor, tenant=tenant, category=cat)
    qs = CategoryService.list_categories(actor=actor, tenant=tenant)
    assert not any(c.pk == cat.pk for c in qs)


def test_soft_deleted_slug_can_be_reused(actor, tenant):
    cat = CategoryService.create_category(actor=actor, tenant=tenant, payload={"name": "Reusable", "slug": "reusable"})
    SoftDeleteService.soft_delete_category(actor=actor, tenant=tenant, category=cat)
    recreated = CategoryService.create_category(actor=actor, tenant=tenant, payload={"name": "Reusable 2", "slug": "reusable"})
    assert recreated.pk != cat.pk