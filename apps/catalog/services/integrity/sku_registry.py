# apps/catalog/services/integrity/sku_registry.py

from django.db import transaction

from apps.catalog.access.assertions import CatalogAssertions

__all__ = ["SkuRegistry"]


class SkuRegistry:
    @staticmethod
    def _product_qs(tenant, sku, *, exclude_pk=None):
        from apps.catalog.models import Product
        qs = Product.objects.for_tenant(tenant).by_sku(sku)
        if exclude_pk is not None:
            qs = qs.exclude(pk=exclude_pk)
        return qs

    @staticmethod
    def _variant_qs(tenant, sku, *, exclude_pk=None):
        from apps.catalog.models import ProductVariant
        qs = ProductVariant.objects.for_tenant(tenant).by_sku(sku)
        if exclude_pk is not None:
            qs = qs.exclude(pk=exclude_pk)
        return qs

    @staticmethod
    def _barcode_product_qs(tenant, barcode, *, exclude_pk=None):
        from apps.catalog.models import Product
        if not barcode:
            return Product.objects.none()
        qs = Product.objects.for_tenant(tenant).by_barcode(barcode)
        if exclude_pk is not None:
            qs = qs.exclude(pk=exclude_pk)
        return qs

    @staticmethod
    def _barcode_variant_qs(tenant, barcode, *, exclude_pk=None):
        from apps.catalog.models import ProductVariant
        if not barcode:
            return ProductVariant.objects.none()
        qs = ProductVariant.objects.for_tenant(tenant).by_barcode(barcode)
        if exclude_pk is not None:
            qs = qs.exclude(pk=exclude_pk)
        return qs

    @staticmethod
    def assert_product_sku_available(tenant, sku, *, exclude_pk=None):
        if not sku:
            return
        existing = SkuRegistry._product_qs(tenant, sku, exclude_pk=exclude_pk).first()
        CatalogAssertions.assert_sku_available(existing_product=existing)

    @staticmethod
    def assert_variant_sku_available(tenant, sku, *, exclude_pk=None):
        if not sku:
            return
        existing = SkuRegistry._variant_qs(tenant, sku, exclude_pk=exclude_pk).first()
        CatalogAssertions.assert_sku_available(existing_variant=existing)

    @staticmethod
    def assert_barcode_available(tenant, barcode, *, exclude_pk=None):
        if not barcode:
            return
        product_hit = SkuRegistry._barcode_product_qs(tenant, barcode, exclude_pk=exclude_pk).first()
        if product_hit is not None:
            from apps.catalog.exceptions import BarcodeAlreadyExistsError
            raise BarcodeAlreadyExistsError(details={"scope": "product", "barcode": barcode, "id": str(product_hit.pk)})
        variant_hit = SkuRegistry._barcode_variant_qs(tenant, barcode, exclude_pk=exclude_pk).first()
        if variant_hit is not None:
            from apps.catalog.exceptions import BarcodeAlreadyExistsError
            raise BarcodeAlreadyExistsError(details={"scope": "variant", "barcode": barcode, "id": str(variant_hit.pk)})

    @staticmethod
    def claim_product_sku(tenant, sku, product):
        if not sku or product is None:
            return
        SkuRegistry.assert_product_sku_available(tenant, sku, exclude_pk=product.pk)

    @staticmethod
    def claim_variant_sku(tenant, sku, variant):
        if not sku or variant is None:
            return
        SkuRegistry.assert_variant_sku_available(tenant, sku, exclude_pk=variant.pk)

    @staticmethod
    def release_product_sku(tenant, product):
        return None

    @staticmethod
    def release_variant_sku(tenant, variant):
        return None

    @staticmethod
    @transaction.atomic
    def reassign_product_sku(*, tenant, product, new_sku):
        from apps.catalog.validators import validate_catalog_sku
        new_sku = validate_catalog_sku(new_sku)
        SkuRegistry.assert_product_sku_available(tenant, new_sku, exclude_pk=product.pk)
        product.sku = new_sku
        product.save(update_fields=["sku", "updated_at"])
        SkuRegistry.claim_product_sku(tenant, new_sku, product)
        return product

    @staticmethod
    @transaction.atomic
    def reassign_variant_sku(*, tenant, variant, new_sku):
        from apps.catalog.validators import validate_catalog_sku
        new_sku = validate_catalog_sku(new_sku)
        SkuRegistry.assert_variant_sku_available(tenant, new_sku, exclude_pk=variant.pk)
        variant.sku = new_sku
        variant.save(update_fields=["sku", "updated_at"])
        SkuRegistry.claim_variant_sku(tenant, new_sku, variant)
        return variant