# apps/catalog/tests/test_services/test_product_image.py

import pytest

from apps.catalog.constants import CATALOG_MAX_IMAGES_PER_PRODUCT
from apps.catalog.exceptions import (
    ProductImageLimitError,
    ProductImageNotFoundError,
)
from apps.catalog.models import ProductImage
from apps.catalog.services import ProductImageService, SoftDeleteService


def test_add_image(actor, tenant, product):
    image = ProductImageService.add_image(actor=actor, tenant=tenant, product=product, payload={"url": "https://cdn.test.local/a.png"})
    assert image.pk is not None
    assert image.is_primary is False


def test_add_primary_image_clears_previous(actor, tenant, product):
    first = ProductImageService.add_image(actor=actor, tenant=tenant, product=product, payload={"url": "https://cdn.test.local/1.png", "is_primary": True})
    second = ProductImageService.add_image(actor=actor, tenant=tenant, product=product, payload={"url": "https://cdn.test.local/2.png", "is_primary": True})
    first.refresh_from_db()
    assert first.is_primary is False
    assert second.is_primary is True


def test_add_image_limit_raises(actor, tenant, product):
    for i in range(CATALOG_MAX_IMAGES_PER_PRODUCT):
        ProductImageService.add_image(actor=actor, tenant=tenant, product=product, payload={"url": f"https://cdn.test.local/img-{i}.png"})
    with pytest.raises(ProductImageLimitError):
        ProductImageService.add_image(actor=actor, tenant=tenant, product=product, payload={"url": "https://cdn.test.local/overflow.png"})


def test_set_primary_image(actor, tenant, product):
    first = ProductImageService.add_image(actor=actor, tenant=tenant, product=product, payload={"url": "https://cdn.test.local/x.png"})
    second = ProductImageService.add_image(actor=actor, tenant=tenant, product=product, payload={"url": "https://cdn.test.local/y.png"})
    ProductImageService.set_primary_image(actor=actor, tenant=tenant, image=second)
    first.refresh_from_db()
    second.refresh_from_db()
    assert first.is_primary is False
    assert second.is_primary is True


def test_remove_primary_image_promotes_next(actor, tenant, product):
    first = ProductImageService.add_image(actor=actor, tenant=tenant, product=product, payload={"url": "https://cdn.test.local/1.png", "is_primary": True})
    second = ProductImageService.add_image(actor=actor, tenant=tenant, product=product, payload={"url": "https://cdn.test.local/2.png"})
    SoftDeleteService.soft_delete_image(actor=actor, tenant=tenant, image=first)
    second.refresh_from_db()
    assert second.is_primary is True


def test_get_image_not_found(actor, tenant):
    with pytest.raises(ProductImageNotFoundError):
        ProductImageService.get_image(actor=actor, tenant=tenant, image_id="00000000-0000-0000-0000-000000000000")


def test_soft_delete_image(actor, tenant, product):
    image = ProductImageService.add_image(actor=actor, tenant=tenant, product=product, payload={"url": "https://cdn.test.local/z.png"})
    SoftDeleteService.soft_delete_image(actor=actor, tenant=tenant, image=image)
    assert ProductImage.objects.for_tenant(product.tenant).filter(pk=image.pk).exists() is False