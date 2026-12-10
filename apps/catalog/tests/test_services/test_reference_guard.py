# apps/catalog/tests/test_services/test_reference_guard.py

import pytest

from apps.catalog.exceptions import (
    CategoryHasChildrenError,
    CategoryHasProductsError,
    ProductHasVariantsError,
    ProductReferencedError,
    UnitOfMeasureInUseError,
)
from apps.catalog.services import ReferenceGuard


def test_category_has_children(category):
    from apps.catalog.models import Category
    Category.objects.create(tenant=category.tenant, name="Child", slug="child", parent=category)
    assert ReferenceGuard.category_has_children(category) is True


def test_assert_category_deletable_raises_on_children(category):
    from apps.catalog.models import Category
    Category.objects.create(tenant=category.tenant, name="Child", slug="child", parent=category)
    with pytest.raises(CategoryHasChildrenError):
        ReferenceGuard.assert_category_deletable(category)


def test_assert_category_deletable_raises_on_products(category, product):
    with pytest.raises(CategoryHasProductsError):
        ReferenceGuard.assert_category_deletable(category)


def test_assert_unit_of_measure_deletable_raises(unit_of_measure, product):
    with pytest.raises(UnitOfMeasureInUseError):
        ReferenceGuard.assert_unit_of_measure_deletable(unit_of_measure)


def test_assert_product_deletable_raises_on_variants(product, variant):
    with pytest.raises(ProductHasVariantsError):
        ReferenceGuard.assert_product_deletable(product)


def test_assert_product_deletable_raises_on_attributes(product, attribute_value):
    with pytest.raises(ProductReferencedError):
        ReferenceGuard.assert_product_deletable(product)


def test_cascade_archive(product, variant):
    from apps.catalog.constants import CatalogStatus, ProductLifecycleStage, VariantStatus
    ReferenceGuard.cascade_archive(product)
    product.refresh_from_db()
    variant.refresh_from_db()
    assert product.status == CatalogStatus.ARCHIVED
    assert product.lifecycle_stage == ProductLifecycleStage.OBSOLETE
    assert variant.status == VariantStatus.DISCONTINUED