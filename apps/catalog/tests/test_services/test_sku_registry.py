# apps/catalog/tests/test_services/test_sku_registry.py

import pytest

from apps.catalog.exceptions import (
    BarcodeAlreadyExistsError,
    SkuAlreadyExistsError,
)
from apps.catalog.services import SkuRegistry


def test_assert_product_sku_available_passes_when_free(tenant):
    SkuRegistry.assert_product_sku_available(tenant, "FREE-SKU-1")


def test_assert_product_sku_available_raises_when_taken(tenant, product):
    with pytest.raises(SkuAlreadyExistsError):
        SkuRegistry.assert_product_sku_available(tenant, product.sku)


def test_assert_product_sku_available_exclude_pk(tenant, product):
    SkuRegistry.assert_product_sku_available(tenant, product.sku, exclude_pk=product.pk)


def test_assert_variant_sku_available_raises_when_taken(tenant, variant):
    with pytest.raises(SkuAlreadyExistsError):
        SkuRegistry.assert_variant_sku_available(tenant, variant.sku)


def test_assert_barcode_available_across_product_and_variant(tenant, product, variant):
    product.barcode = "BC-1"
    product.save(update_fields=["barcode", "updated_at"])
    variant.barcode = "BC-2"
    variant.save(update_fields=["barcode", "updated_at"])
    with pytest.raises(BarcodeAlreadyExistsError):
        SkuRegistry.assert_barcode_available(tenant, "BC-1")
    with pytest.raises(BarcodeAlreadyExistsError):
        SkuRegistry.assert_barcode_available(tenant, "BC-2")


def test_assert_barcode_available_blank_passes(tenant):
    SkuRegistry.assert_barcode_available(tenant, "")


def test_release_and_reclaim_product_sku(actor, tenant):
    from apps.catalog.services import ProductService, SoftDeleteService
    from apps.catalog.models import Product
    product = ProductService.create_product(actor=actor, tenant=tenant, payload={"name": "Claim", "sku": "CLAIM-1"})
    SoftDeleteService.soft_delete_product(actor=actor, tenant=tenant, product=product)
    SkuRegistry.assert_product_sku_available(tenant, "CLAIM-1")
    restored = ProductService.restore_product(actor=actor, tenant=tenant, product=Product.objects.all_objects().get(pk=product.pk))
    assert restored.sku == "CLAIM-1"