# apps/catalog/services/integrity/reference_guard.py

from django.db import transaction

from apps.catalog.exceptions import (
    CategoryHasChildrenError,
    CategoryHasProductsError,
    ProductHasVariantsError,
    ProductReferencedError,
    UnitOfMeasureInUseError,
)

__all__ = ["ReferenceGuard"]


class ReferenceGuard:
    @staticmethod
    def category_has_children(category):
        if category is None:
            return False
        return category.children.filter(is_deleted=False).exists()

    @staticmethod
    def category_has_products(category):
        if category is None:
            return False
        return category.products.filter(is_deleted=False).exists()

    @staticmethod
    def unit_of_measure_has_products(unit_of_measure):
        if unit_of_measure is None:
            return False
        return unit_of_measure.products.filter(is_deleted=False).exists()

    @staticmethod
    def product_has_variants(product):
        if product is None:
            return False
        return product.variants.filter(is_deleted=False).exists()

    @staticmethod
    def product_has_attribute_values(product):
        if product is None:
            return False
        return product.attribute_values.filter(is_deleted=False).exists()

    @staticmethod
    def product_has_images(product):
        if product is None:
            return False
        return product.images.filter(is_deleted=False).exists()

    @staticmethod
    def variant_has_attribute_values(variant):
        if variant is None:
            return False
        return variant.attribute_values.filter(is_deleted=False).exists()

    @staticmethod
    def attribute_has_values(attribute):
        if attribute is None:
            return False
        return attribute.values.filter(is_deleted=False).exists()

    @staticmethod
    def assert_category_deletable(category):
        if ReferenceGuard.category_has_children(category):
            raise CategoryHasChildrenError(details={"category_id": str(category.pk)})
        if ReferenceGuard.category_has_products(category):
            raise CategoryHasProductsError(details={"category_id": str(category.pk)})

    @staticmethod
    def assert_unit_of_measure_deletable(unit_of_measure):
        if ReferenceGuard.unit_of_measure_has_products(unit_of_measure):
            raise UnitOfMeasureInUseError(details={"unit_of_measure_id": str(unit_of_measure.pk)})

    @staticmethod
    def assert_product_deletable(product):
        if ReferenceGuard.product_has_variants(product):
            raise ProductHasVariantsError(details={"product_id": str(product.pk)})
        if ReferenceGuard.product_has_attribute_values(product):
            raise ProductReferencedError(details={"product_id": str(product.pk), "reason": "attribute_values"})

    @staticmethod
    def assert_variant_deletable(variant):
        if ReferenceGuard.variant_has_attribute_values(variant):
            raise ProductReferencedError(details={"variant_id": str(variant.pk), "reason": "attribute_values"})

    @staticmethod
    def assert_attribute_deletable(attribute):
        if ReferenceGuard.attribute_has_values(attribute):
            raise ProductReferencedError(details={"attribute_id": str(attribute.pk), "reason": "attribute_values"})

    @staticmethod
    @transaction.atomic
    def cascade_archive(product, *, by=None):
        from apps.catalog.constants import CatalogStatus, ProductLifecycleStage, VariantStatus
        for variant in product.variants.filter(is_deleted=False).exclude(status=VariantStatus.DISCONTINUED):
            variant.status = VariantStatus.DISCONTINUED
            variant.updated_by = by
            variant.save(update_fields=["status", "updated_by", "updated_at"])
        product.status = CatalogStatus.ARCHIVED
        product.lifecycle_stage = ProductLifecycleStage.OBSOLETE
        product.is_sellable = False
        product.is_purchasable = False
        product.updated_by = by
        product.save(update_fields=["status", "lifecycle_stage", "is_sellable", "is_purchasable", "updated_by", "updated_at"])
        return product