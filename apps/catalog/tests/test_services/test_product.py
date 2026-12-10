# apps/catalog/tests/test_services/test_product.py

import pytest

from apps.catalog.constants import CatalogStatus, ProductLifecycleStage
from apps.catalog.exceptions import (
    BarcodeAlreadyExistsError,
    CatalogPermissionDenied,
    ProductHasVariantsError,
    ProductNotFoundError,
    ProductReferencedError,
    SkuAlreadyExistsError,
    SlugAlreadyExistsError,
)
from apps.catalog.models import Product
from apps.catalog.services import ActivationService, ArchivingService, ProductService, SoftDeleteService


def test_create_product(actor, tenant, category, unit_of_measure):
    product = ProductService.create_product(
        actor=actor,
        tenant=tenant,
        payload={"name": "Widget", "sku": "WIDGET-1", "category": category, "unit_of_measure": unit_of_measure},
    )
    assert product.pk is not None
    assert product.sku == "WIDGET-1"
    assert product.status == CatalogStatus.DRAFT


def test_create_product_duplicate_sku_raises(actor, tenant, product):
    with pytest.raises(SkuAlreadyExistsError):
        ProductService.create_product(actor=actor, tenant=tenant, payload={"name": "Dup", "sku": product.sku})


def test_create_product_duplicate_slug_raises(actor, tenant, product):
    with pytest.raises(SlugAlreadyExistsError):
        ProductService.create_product(actor=actor, tenant=tenant, payload={"name": "Dup2", "sku": "SKU-NEW-1", "slug": product.slug})


def test_create_product_duplicate_barcode_raises(actor, tenant, product):
    product.barcode = "1234567890"
    product.save(update_fields=["barcode", "updated_at"])
    with pytest.raises(BarcodeAlreadyExistsError):
        ProductService.create_product(actor=actor, tenant=tenant, payload={"name": "Dup3", "sku": "SKU-NEW-2", "barcode": "1234567890"})


def test_create_product_cross_tenant_category_denied(actor, tenant, other_category):
    with pytest.raises(CatalogPermissionDenied):
        ProductService.create_product(actor=actor, tenant=tenant, payload={"name": "X", "sku": "X-1", "category": other_category})


def test_update_product(actor, tenant, product):
    updated = ProductService.update_product(actor=actor, tenant=tenant, product=product, payload={"name": "Renamed", "sell_price": "10.500000"})
    assert updated.name == "Renamed"
    assert str(updated.sell_price) == "10.500000"


def test_publish_product(actor, tenant):
    product = ProductService.create_product(actor=actor, tenant=tenant, payload={"name": "To Publish", "sku": "PUB-1"})
    published = ProductService.publish_product(actor=actor, tenant=tenant, product=product)
    assert published.status == CatalogStatus.ACTIVE
    assert published.lifecycle_stage == ProductLifecycleStage.ACTIVE


def test_discontinue_product(actor, tenant, product):
    discontinued = ProductService.discontinue_product(actor=actor, tenant=tenant, product=product)
    assert discontinued.lifecycle_stage == ProductLifecycleStage.DISCONTINUED
    assert discontinued.is_sellable is False
    assert discontinued.is_purchasable is False


def test_archive_product(actor, tenant, product):
    archived = ArchivingService.archive_product(actor=actor, tenant=tenant, product=product)
    assert archived.status == CatalogStatus.ARCHIVED
    assert archived.lifecycle_stage == ProductLifecycleStage.OBSOLETE


def test_soft_delete_with_variants_raises(actor, tenant, product, variant):
    with pytest.raises(ProductHasVariantsError):
        SoftDeleteService.soft_delete_product(actor=actor, tenant=tenant, product=product)


def test_soft_delete_with_attributes_raises(actor, tenant, product, attribute_value):
    with pytest.raises(ProductReferencedError):
        SoftDeleteService.soft_delete_product(actor=actor, tenant=tenant, product=product)


def test_soft_delete_product(actor, tenant):
    product = ProductService.create_product(actor=actor, tenant=tenant, payload={"name": "Disposable", "sku": "DISP-1"})
    SoftDeleteService.soft_delete_product(actor=actor, tenant=tenant, product=product)
    assert Product.objects.for_tenant(tenant).filter(pk=product.pk).exists() is False


def test_restore_product_with_available_sku(actor, tenant):
    product = ProductService.create_product(actor=actor, tenant=tenant, payload={"name": "Restorable", "sku": "RST-1"})
    SoftDeleteService.soft_delete_product(actor=actor, tenant=tenant, product=product)
    restored = ProductService.restore_product(actor=actor, tenant=tenant, product=Product.objects.all_objects().get(pk=product.pk))
    assert restored.is_deleted is False


def test_restore_product_with_conflicting_sku_raises(actor, tenant):
    product = ProductService.create_product(actor=actor, tenant=tenant, payload={"name": "First", "sku": "CONF-1"})
    SoftDeleteService.soft_delete_product(actor=actor, tenant=tenant, product=product)
    ProductService.create_product(actor=actor, tenant=tenant, payload={"name": "Second", "sku": "CONF-1"})
    with pytest.raises(SkuAlreadyExistsError):
        ProductService.restore_product(actor=actor, tenant=tenant, product=Product.objects.all_objects().get(pk=product.pk))


def test_get_product_not_found(actor, tenant):
    with pytest.raises(ProductNotFoundError):
        ProductService.get_product(actor=actor, tenant=tenant, product_id="00000000-0000-0000-0000-000000000000")


def test_list_products_filter_by_stock_tracked(actor, tenant):
    tracked = ProductService.create_product(actor=actor, tenant=tenant, payload={"name": "Tracked", "sku": "TRK-1", "is_stock_tracked": True})
    untracked = ProductService.create_product(actor=actor, tenant=tenant, payload={"name": "Untracked", "sku": "UNTRK-1", "is_stock_tracked": False})
    result = list(ProductService.list_products(actor=actor, tenant=tenant, filters={"is_stock_tracked": True}))
    assert tracked in result
    assert untracked not in result