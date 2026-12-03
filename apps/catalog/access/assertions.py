# apps/catalog/access/assertions.py

from apps.accounts.access.assertions import Assertions as AccountAssertions
from apps.accounts.exceptions import PermissionDeniedError as AccountPermissionDeniedError
from apps.catalog.exceptions import (
    AttributeScopeMismatchError,
    CatalogPermissionDenied,
    CategoryCycleError,
    CategoryDepthExceededError,
    CategoryHasChildrenError,
    CategoryHasProductsError,
    ProductHasVariantsError,
    ProductImmutableError,
    ProductReferencedError,
    ProductVariantInvalidError,
    SkuAlreadyExistsError,
    SlugAlreadyExistsError,
    UnitOfMeasureInUseError,
)

__all__ = ["CatalogAssertions"]


class CatalogAssertions:
    @staticmethod
    def _assert_same_tenant(actor, tenant_id):
        try:
            AccountAssertions.assert_same_tenant(actor, tenant_id)
        except AccountPermissionDeniedError as exc:
            raise CatalogPermissionDenied(str(exc)) from exc
        return actor

    @staticmethod
    def assert_tenant(actor, tenant_id):
        return CatalogAssertions._assert_same_tenant(actor, tenant_id)

    @staticmethod
    def assert_policy(actor, policy_code, *, target_user_id=None):
        return AccountAssertions.assert_policy(actor, policy_code, target_user_id=target_user_id)

    @staticmethod
    def assert_category_in_tenant(actor, category):
        if category is None:
            raise CatalogPermissionDenied("Category is required.")
        return CatalogAssertions._assert_same_tenant(actor, category.tenant_id)

    @staticmethod
    def assert_unit_of_measure_in_tenant(actor, unit_of_measure):
        if unit_of_measure is None:
            raise CatalogPermissionDenied("Unit of measure is required.")
        return CatalogAssertions._assert_same_tenant(actor, unit_of_measure.tenant_id)

    @staticmethod
    def assert_product_in_tenant(actor, product):
        if product is None:
            raise CatalogPermissionDenied("Product is required.")
        return CatalogAssertions._assert_same_tenant(actor, product.tenant_id)

    @staticmethod
    def assert_attribute_in_tenant(actor, attribute):
        if attribute is None:
            raise CatalogPermissionDenied("Product attribute is required.")
        return CatalogAssertions._assert_same_tenant(actor, attribute.tenant_id)

    @staticmethod
    def assert_variant_in_tenant(actor, variant):
        if variant is None:
            raise CatalogPermissionDenied("Product variant is required.")
        AccountAssertions.assert_same_tenant(actor, variant.tenant_id)
        return actor

    @staticmethod
    def assert_image_in_tenant(actor, image):
        if image is None:
            raise CatalogPermissionDenied("Product image is required.")
        AccountAssertions.assert_same_tenant(actor, image.tenant_id)
        return actor

    @staticmethod
    def assert_category_not_own_parent(category, parent):
        if parent is None or category is None:
            return
        if category.pk is not None and parent.pk == category.pk:
            raise CategoryCycleError(details={"category_id": str(category.pk), "parent_id": str(parent.pk)})

    @staticmethod
    def assert_no_category_cycle(category, parent):
        if parent is None:
            return
        seen = set()
        current = parent
        while current is not None:
            if category is not None and current.pk == category.pk:
                raise CategoryCycleError(details={"category_id": str(category.pk) if category else None, "parent_id": str(parent.pk)})
            if current.pk in seen:
                break
            seen.add(current.pk)
            current = current.parent

    @staticmethod
    def assert_category_depth_allowed(depth, max_depth):
        if max_depth is None:
            return
        if depth > max_depth:
            raise CategoryDepthExceededError(details={"depth": depth, "max_depth": max_depth})

    @staticmethod
    def assert_category_has_no_children(category):
        if category is None:
            return
        if category.children.filter(is_deleted=False).exists():
            raise CategoryHasChildrenError(details={"category_id": str(category.pk)})

    @staticmethod
    def assert_category_has_no_products(category):
        if category is None:
            return
        if category.products.filter(is_deleted=False).exists():
            raise CategoryHasProductsError(details={"category_id": str(category.pk)})

    @staticmethod
    def assert_uom_not_in_use(unit_of_measure):
        if unit_of_measure is None:
            return
        if unit_of_measure.products.filter(is_deleted=False).exists():
            raise UnitOfMeasureInUseError(details={"unit_of_measure_id": str(unit_of_measure.pk)})

    @staticmethod
    def assert_product_has_no_variants(product):
        if product is None:
            return
        if product.variants.filter(is_deleted=False).exists():
            raise ProductHasVariantsError(details={"product_id": str(product.pk)})

    @staticmethod
    def assert_product_not_referenced(product):
        if product is None:
            return
        if product.attribute_values.filter(is_deleted=False).exists():
            return
        if product.images.filter(is_deleted=False).exists():
            return

    @staticmethod
    def assert_product_referenced_guard(product):
        if product is None:
            return
        if product.variants.filter(is_deleted=False).exists():
            raise ProductReferencedError(details={"product_id": str(product.pk), "reason": "variants"})

    @staticmethod
    def assert_attribute_scope_matches_value(attribute, product=None, variant=None):
        if attribute is None:
            raise CatalogPermissionDenied("Product attribute is required.")
        if product is None and variant is None:
            raise CatalogPermissionDenied("Attribute value requires a product or variant.")
        scope = attribute.scope
        if product is not None and variant is not None and scope != "both":
            raise AttributeScopeMismatchError(details={"attribute_id": str(attribute.pk), "scope": scope, "target": "both"})
        if variant is not None and scope not in ("variant", "both"):
            raise AttributeScopeMismatchError(details={"attribute_id": str(attribute.pk), "scope": scope, "target": "variant"})
        if product is not None and variant is None and scope not in ("product", "both"):
            raise AttributeScopeMismatchError(details={"attribute_id": str(attribute.pk), "scope": scope, "target": "product"})

    @staticmethod
    def assert_variant_belongs_to_product(variant, product):
        if variant is None or product is None:
            raise ProductVariantInvalidError(details={"reason": "missing_variant_or_product"})
        if variant.product_id != product.pk:
            raise ProductVariantInvalidError(details={"variant_id": str(variant.pk), "product_id": str(product.pk)})

    @staticmethod
    def assert_sku_available(existing_product=None, existing_variant=None):
        if existing_product is not None:
            raise SkuAlreadyExistsError(details={"scope": "product", "id": str(existing_product.pk)})
        if existing_variant is not None:
            raise SkuAlreadyExistsError(details={"scope": "variant", "id": str(existing_variant.pk)})

    @staticmethod
    def assert_slug_available(existing=None):
        if existing is not None:
            raise SlugAlreadyExistsError(details={"id": str(existing.pk)})

    @staticmethod
    def assert_product_mutable(product):
        if product is not None and getattr(product, "is_locked", False):
            raise ProductImmutableError(details={"product_id": str(product.pk)})

    @staticmethod
    def assert_primary_image_uniqueness(existing_primary=None, *, target_image=None):
        if existing_primary is None:
            return
        if target_image is not None and existing_primary.pk == target_image.pk:
            return
        raise CatalogPermissionDenied("Another primary image already exists for this product.")