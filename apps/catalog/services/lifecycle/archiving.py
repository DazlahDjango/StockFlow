# apps/catalog/services/lifecycle/archiving.py

from django.db import transaction

from apps.catalog.access.assertions import CatalogAssertions
from apps.catalog.constants import CatalogStatus, ProductLifecycleStage, VariantStatus
from apps.catalog.exceptions import CategoryHasChildrenError, CategoryHasProductsError, ProductHasVariantsError
from apps.catalog.services.audit import CatalogAudit

__all__ = ["ArchivingService"]


class ArchivingService:
    @staticmethod
    @transaction.atomic
    def archive_category(*, actor, tenant, category, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.category.archive")
        CatalogAssertions.assert_category_in_tenant(actor, category)
        if category.children.filter(is_deleted=False).exists():
            raise CategoryHasChildrenError(details={"category_id": str(category.pk)})
        if category.products.filter(is_deleted=False).exists():
            raise CategoryHasProductsError(details={"category_id": str(category.pk)})
        before = category
        category.status = CatalogStatus.ARCHIVED
        category.updated_by = actor.user if hasattr(actor, "user") else None
        category.save(update_fields=["status", "updated_by", "updated_at"])
        CatalogAudit.record_category(category=category, actor=actor, tenant=tenant, event_code="catalog.category_archived", before=before, request=request)
        return category

    @staticmethod
    @transaction.atomic
    def archive_product(*, actor, tenant, product, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product.archive")
        CatalogAssertions.assert_product_in_tenant(actor, product)
        before = product
        product.status = CatalogStatus.ARCHIVED
        product.lifecycle_stage = ProductLifecycleStage.OBSOLETE
        product.is_sellable = False
        product.is_purchasable = False
        product.updated_by = actor.user if hasattr(actor, "user") else None
        product.save(update_fields=["status", "lifecycle_stage", "is_sellable", "is_purchasable", "updated_by", "updated_at"])
        CatalogAudit.record_product(product=product, actor=actor, tenant=tenant, event_code="catalog.product_archived", before=before, request=request)
        return product

    @staticmethod
    @transaction.atomic
    def archive_variant(*, actor, tenant, variant, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_variant.archive")
        CatalogAssertions.assert_variant_in_tenant(actor, variant)
        before = variant
        variant.status = VariantStatus.DISCONTINUED
        variant.updated_by = actor.user if hasattr(actor, "user") else None
        variant.save(update_fields=["status", "updated_by", "updated_at"])
        CatalogAudit.record_variant(variant=variant, actor=actor, tenant=tenant, event_code="catalog.variant_archived", before=before, request=request)
        return variant

    @staticmethod
    @transaction.atomic
    def archive_product_variants(*, actor, tenant, product, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_variant.archive")
        CatalogAssertions.assert_product_in_tenant(actor, product)
        variants = product.variants.filter(is_deleted=False).exclude(status=VariantStatus.DISCONTINUED)
        updated = []
        for variant in variants:
            before = variant
            variant.status = VariantStatus.DISCONTINUED
            variant.updated_by = actor.user if hasattr(actor, "user") else None
            variant.save(update_fields=["status", "updated_by", "updated_at"])
            CatalogAudit.record_variant(variant=variant, actor=actor, tenant=tenant, event_code="catalog.variant_archived", before=before, request=request)
            updated.append(variant)
        return updated

    @staticmethod
    @transaction.atomic
    def cascade_archive_product(*, actor, tenant, product, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product.archive")
        CatalogAssertions.assert_product_in_tenant(actor, product)
        ArchivingService.archive_product_variants(actor=actor, tenant=tenant, product=product, request=request)
        before = product
        product.status = CatalogStatus.ARCHIVED
        product.lifecycle_stage = ProductLifecycleStage.OBSOLETE
        product.is_sellable = False
        product.is_purchasable = False
        product.updated_by = actor.user if hasattr(actor, "user") else None
        product.save(update_fields=["status", "lifecycle_stage", "is_sellable", "is_purchasable", "updated_by", "updated_at"])
        CatalogAudit.record_product(product=product, actor=actor, tenant=tenant, event_code="catalog.product_archived", before=before, request=request)
        return product