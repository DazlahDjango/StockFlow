# apps/catalog/tests/test_integration/test_cross_tenant_isolation.py

import pytest

from apps.catalog.access.assertions import CatalogAssertions
from apps.catalog.exceptions import (
    CatalogPermissionDenied,
    CategoryNotFoundError,
    ProductNotFoundError,
)
from apps.catalog.models import Category, Product, ProductAttribute, ProductVariant, UnitOfMeasure
from apps.catalog.services import (
    CategoryService,
    ProductAttributeService,
    ProductService,
    ProductVariantService,
    UnitOfMeasureService,
)


def test_product_queryset_fail_closed_without_tenant():
    assert Product.objects.for_tenant(None).count() == 0


def test_category_queryset_fail_closed_without_tenant():
    assert Category.objects.for_tenant(None).count() == 0


def test_uom_queryset_fail_closed_without_tenant():
    assert UnitOfMeasure.objects.for_tenant(None).count() == 0


def test_variant_queryset_fail_closed_without_tenant():
    assert ProductVariant.objects.for_tenant(None).count() == 0


def test_attribute_queryset_fail_closed_without_tenant():
    assert ProductAttribute.objects.for_tenant(None).count() == 0


def test_category_not_visible_across_tenants(actor, tenant, other_category):
    with pytest.raises(CategoryNotFoundError):
        CategoryService.get_category(actor=actor, tenant=tenant, category_id=other_category.pk)


def test_product_not_visible_across_tenants(actor, tenant, other_product):
    with pytest.raises(ProductNotFoundError):
        ProductService.get_product(actor=actor, tenant=tenant, product_id=other_product.pk)


def test_actor_from_other_tenant_cannot_create_product(other_actor, tenant):
    with pytest.raises(CatalogPermissionDenied):
        ProductService.create_product(actor=other_actor, tenant=tenant, payload={"name": "X", "sku": "XT-1"})


def test_actor_from_other_tenant_cannot_create_category(other_actor, tenant):
    with pytest.raises(CatalogPermissionDenied):
        CategoryService.create_category(actor=other_actor, tenant=tenant, payload={"name": "X"})


def test_actor_from_other_tenant_cannot_create_uom(other_actor, tenant):
    with pytest.raises(CatalogPermissionDenied):
        UnitOfMeasureService.create_unit_of_measure(actor=other_actor, tenant=tenant, payload={"name": "X", "code": "XX"})


def test_actor_from_other_tenant_cannot_create_attribute(other_actor, tenant):
    with pytest.raises(CatalogPermissionDenied):
        ProductAttributeService.create_attribute(actor=other_actor, tenant=tenant, payload={"name": "X", "code": "xx", "value_type": "text"})


def test_actor_from_other_tenant_cannot_create_variant(other_actor, tenant, product):
    with pytest.raises(CatalogPermissionDenied):
        ProductVariantService.create_variant(actor=other_actor, tenant=tenant, product=product, payload={"name": "X", "sku": "XV-1"})


def test_assert_category_in_tenant_rejects_cross_tenant(actor, other_category):
    with pytest.raises(CatalogPermissionDenied):
        CatalogAssertions.assert_category_in_tenant(actor, other_category)


def test_assert_product_in_tenant_rejects_cross_tenant(actor, other_product):
    with pytest.raises(CatalogPermissionDenied):
        CatalogAssertions.assert_product_in_tenant(actor, other_product)


def test_assert_tenant_rejects_mismatch(actor, other_tenant):
    with pytest.raises(Exception):
        CatalogAssertions.assert_tenant(actor, other_tenant.pk)


def test_soft_deleted_hidden_from_default_manager(actor, tenant):
    from apps.catalog.services import SoftDeleteService
    product = ProductService.create_product(actor=actor, tenant=tenant, payload={"name": "Hidden", "sku": "HID-1"})
    SoftDeleteService.soft_delete_product(actor=actor, tenant=tenant, product=product)
    assert Product.objects.for_tenant(tenant).filter(pk=product.pk).exists() is False
    assert Product.objects.all_objects().for_tenant(tenant).filter(pk=product.pk, is_deleted=True).exists() is True


def test_cross_tenant_sku_reusable(actor, other_actor, tenant, other_tenant):
    ProductService.create_product(actor=actor, tenant=tenant, payload={"name": "A", "sku": "SHARED-SKU"})
    other = ProductService.create_product(actor=other_actor, tenant=other_tenant, payload={"name": "B", "sku": "SHARED-SKU"})
    assert other.pk is not None