# apps/catalog/services/lifecycle/soft_delete.py

from django.db import transaction

from apps.catalog.access.assertions import CatalogAssertions
from apps.catalog.exceptions import (
    CategoryHasChildrenError,
    CategoryHasProductsError,
    ProductHasVariantsError,
    ProductReferencedError,
    UnitOfMeasureInUseError,
)
from apps.catalog.services.audit import CatalogAudit
from apps.catalog.services.integrity.sku_registry import SkuRegistry

__all__ = ["SoftDeleteService"]


class SoftDeleteService:
    @staticmethod
    @transaction.atomic
    def soft_delete_category(*, actor, tenant, category, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.category.delete")
        CatalogAssertions.assert_category_in_tenant(actor, category)
        if category.children.filter(is_deleted=False).exists():
            raise CategoryHasChildrenError(details={"category_id": str(category.pk)})
        if category.products.filter(is_deleted=False).exists():
            raise CategoryHasProductsError(details={"category_id": str(category.pk)})
        before = category
        category.soft_delete(by=actor.user if hasattr(actor, "user") else None)
        CatalogAudit.record_category(category=category, actor=actor, tenant=tenant, event_code="catalog.category_deleted", before=before, request=request)
        return category

    @staticmethod
    @transaction.atomic
    def soft_delete_unit_of_measure(*, actor, tenant, unit_of_measure, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.unit_of_measure.delete")
        CatalogAssertions.assert_unit_of_measure_in_tenant(actor, unit_of_measure)
        if unit_of_measure.products.filter(is_deleted=False).exists():
            raise UnitOfMeasureInUseError(details={"unit_of_measure_id": str(unit_of_measure.pk)})
        before = unit_of_measure
        unit_of_measure.soft_delete(by=actor.user if hasattr(actor, "user") else None)
        CatalogAudit.record_unit_of_measure(unit_of_measure=unit_of_measure, actor=actor, tenant=tenant, event_code="catalog.uom_deleted", before=before, request=request)
        return unit_of_measure

    @staticmethod
    @transaction.atomic
    def soft_delete_product(*, actor, tenant, product, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product.delete")
        CatalogAssertions.assert_product_in_tenant(actor, product)
        if product.variants.filter(is_deleted=False).exists():
            raise ProductHasVariantsError(details={"product_id": str(product.pk)})
        if product.attribute_values.filter(is_deleted=False).exists():
            raise ProductReferencedError(details={"product_id": str(product.pk), "reason": "attribute_values"})
        before = product
        product.soft_delete(by=actor.user if hasattr(actor, "user") else None)
        SkuRegistry.release_product_sku(tenant, product)
        CatalogAudit.record_product(product=product, actor=actor, tenant=tenant, event_code="catalog.product_deleted", before=before, request=request)
        return product

    @staticmethod
    @transaction.atomic
    def soft_delete_variant(*, actor, tenant, variant, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_variant.delete")
        CatalogAssertions.assert_variant_in_tenant(actor, variant)
        if variant.attribute_values.filter(is_deleted=False).exists():
            raise ProductReferencedError(details={"variant_id": str(variant.pk), "reason": "attribute_values"})
        before = variant
        variant.soft_delete(by=actor.user if hasattr(actor, "user") else None)
        SkuRegistry.release_variant_sku(tenant, variant)
        CatalogAudit.record_variant(variant=variant, actor=actor, tenant=tenant, event_code="catalog.variant_deleted", before=before, request=request)
        return variant

    @staticmethod
    @transaction.atomic
    def soft_delete_attribute(*, actor, tenant, attribute, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_attribute.delete")
        CatalogAssertions.assert_attribute_in_tenant(actor, attribute)
        before = attribute
        attribute.soft_delete(by=actor.user if hasattr(actor, "user") else None)
        CatalogAudit.record_attribute(attribute=attribute, actor=actor, tenant=tenant, event_code="catalog.attribute_deleted", before=before, request=request)
        return attribute

    @staticmethod
    @transaction.atomic
    def soft_delete_attribute_value(*, actor, tenant, value, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_attribute.update")
        before = value
        value.soft_delete(by=actor.user if hasattr(actor, "user") else None)
        CatalogAudit.record_attribute_value(value=value, actor=actor, tenant=tenant, event_code="catalog.attribute_value_removed", before=before, request=request)
        return value

    @staticmethod
    @transaction.atomic
    def soft_delete_image(*, actor, tenant, image, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_image.delete")
        CatalogAssertions.assert_image_in_tenant(actor, image)
        from apps.catalog.models import ProductImage
        before = image
        was_primary = image.is_primary
        image.soft_delete(by=actor.user if hasattr(actor, "user") else None)
        if was_primary:
            next_image = ProductImage.objects.for_tenant(tenant).for_product(image.product).filter(is_deleted=False).order_by("display_order", "id").first()
            if next_image is not None:
                next_image.is_primary = True
                next_image.role = "primary"
                next_image.updated_by = actor.user if hasattr(actor, "user") else None
                next_image.save(update_fields=["is_primary", "role", "updated_by", "updated_at"])
        CatalogAudit.record_image(image=image, actor=actor, tenant=tenant, event_code="catalog.image_removed", before=before, request=request)
        return image