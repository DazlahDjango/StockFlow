# apps/catalog/tests/test_services/test_product_variant.py

import pytest

from apps.catalog.exceptions import (
    BarcodeAlreadyExistsError,
    ProductReferencedError,
    ProductVariantNotFoundError,
    SkuAlreadyExistsError,
)
from apps.catalog.models import ProductVariant
from apps.catalog.services import ActivationService, ArchivingService, ProductVariantService, SoftDeleteService


def test_create_variant(actor, tenant, product):
    variant = ProductVariantService.create_variant(actor=actor, tenant=tenant, product=product, payload={"name": "Small", "sku": "VSMALL-1"})
    assert variant.pk is not None
    assert variant.product_id == product.pk


def test_create_variant_duplicate_sku_raises(actor, tenant, product, variant):
    with pytest.raises(SkuAlreadyExistsError):
        ProductVariantService.create_variant(actor=actor, tenant=tenant, product=product, payload={"name": "Dup", "sku": variant.sku})


def test_update_variant(actor, tenant, variant):
    updated = ProductVariantService.update_variant(actor=actor, tenant=tenant, variant=variant, payload={"name": "Large"})
    assert updated.name == "Large"


def test_activate_variant(actor, tenant, variant):
    from apps.catalog.constants import VariantStatus
    variant.status = VariantStatus.DRAFT
    variant.save(update_fields=["status", "updated_at"])
    activated = ActivationService.activate_variant(actor=actor, tenant=tenant, variant=variant)
    assert activated.status == VariantStatus.ACTIVE


def test_archive_variant(actor, tenant, variant):
    archived = ArchivingService.archive_variant(actor=actor, tenant=tenant, variant=variant)
    from apps.catalog.constants import VariantStatus
    assert archived.status == VariantStatus.DISCONTINUED


def test_soft_delete_variant(actor, tenant, variant):
    SoftDeleteService.soft_delete_variant(actor=actor, tenant=tenant, variant=variant)
    assert ProductVariant.objects.for_tenant(variant.tenant).filter(pk=variant.pk).exists() is False


def test_get_variant_not_found(actor, tenant):
    with pytest.raises(ProductVariantNotFoundError):
        ProductVariantService.get_variant(actor=actor, tenant=tenant, variant_id="00000000-0000-0000-0000-000000000000")