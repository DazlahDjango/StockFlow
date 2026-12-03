# apps/catalog/services/lifecycle/activation.py

from django.db import transaction

from apps.catalog.access.assertions import CatalogAssertions
from apps.catalog.constants import CatalogStatus, ProductLifecycleStage, VariantStatus
from apps.catalog.services.audit import CatalogAudit

__all__ = ["ActivationService"]


class ActivationService:
    @staticmethod
    @transaction.atomic
    def activate_category(*, actor, tenant, category, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.category.update")
        CatalogAssertions.assert_category_in_tenant(actor, category)
        before = category
        category.status = CatalogStatus.ACTIVE
        category.updated_by = actor.user if hasattr(actor, "user") else None
        category.save(update_fields=["status", "updated_by", "updated_at"])
        CatalogAudit.record_category(category=category, actor=actor, tenant=tenant, event_code="catalog.category_updated", before=before, request=request)
        return category

    @staticmethod
    @transaction.atomic
    def deactivate_category(*, actor, tenant, category, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.category.update")
        CatalogAssertions.assert_category_in_tenant(actor, category)
        before = category
        category.status = CatalogStatus.INACTIVE
        category.updated_by = actor.user if hasattr(actor, "user") else None
        category.save(update_fields=["status", "updated_by", "updated_at"])
        CatalogAudit.record_category(category=category, actor=actor, tenant=tenant, event_code="catalog.category_updated", before=before, request=request)
        return category

    @staticmethod
    @transaction.atomic
    def activate_unit_of_measure(*, actor, tenant, unit_of_measure, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.unit_of_measure.update")
        CatalogAssertions.assert_unit_of_measure_in_tenant(actor, unit_of_measure)
        before = unit_of_measure
        unit_of_measure.status = CatalogStatus.ACTIVE
        unit_of_measure.updated_by = actor.user if hasattr(actor, "user") else None
        unit_of_measure.save(update_fields=["status", "updated_by", "updated_at"])
        CatalogAudit.record_unit_of_measure(unit_of_measure=unit_of_measure, actor=actor, tenant=tenant, event_code="catalog.uom_updated", before=before, request=request)
        return unit_of_measure

    @staticmethod
    @transaction.atomic
    def activate_product(*, actor, tenant, product, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product.publish")
        CatalogAssertions.assert_product_in_tenant(actor, product)
        before = product
        product.status = CatalogStatus.ACTIVE
        if product.lifecycle_stage in (ProductLifecycleStage.NEW, ""):
            product.lifecycle_stage = ProductLifecycleStage.ACTIVE
        product.updated_by = actor.user if hasattr(actor, "user") else None
        product.save(update_fields=["status", "lifecycle_stage", "updated_by", "updated_at"])
        CatalogAudit.record_product(product=product, actor=actor, tenant=tenant, event_code="catalog.product_published", before=before, request=request)
        return product

    @staticmethod
    @transaction.atomic
    def deactivate_product(*, actor, tenant, product, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product.update")
        CatalogAssertions.assert_product_in_tenant(actor, product)
        before = product
        product.status = CatalogStatus.INACTIVE
        product.updated_by = actor.user if hasattr(actor, "user") else None
        product.save(update_fields=["status", "updated_by", "updated_at"])
        CatalogAudit.record_product(product=product, actor=actor, tenant=tenant, event_code="catalog.product_updated", before=before, request=request)
        return product

    @staticmethod
    @transaction.atomic
    def activate_attribute(*, actor, tenant, attribute, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_attribute.update")
        CatalogAssertions.assert_attribute_in_tenant(actor, attribute)
        before = attribute
        attribute.status = CatalogStatus.ACTIVE
        attribute.updated_by = actor.user if hasattr(actor, "user") else None
        attribute.save(update_fields=["status", "updated_by", "updated_at"])
        CatalogAudit.record_attribute(attribute=attribute, actor=actor, tenant=tenant, event_code="catalog.attribute_updated", before=before, request=request)
        return attribute

    @staticmethod
    @transaction.atomic
    def activate_variant(*, actor, tenant, variant, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_variant.update")
        CatalogAssertions.assert_variant_in_tenant(actor, variant)
        before = variant
        variant.status = VariantStatus.ACTIVE
        variant.updated_by = actor.user if hasattr(actor, "user") else None
        variant.save(update_fields=["status", "updated_by", "updated_at"])
        CatalogAudit.record_variant(variant=variant, actor=actor, tenant=tenant, event_code="catalog.variant_updated", before=before, request=request)
        return variant

    @staticmethod
    @transaction.atomic
    def deactivate_variant(*, actor, tenant, variant, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_variant.update")
        CatalogAssertions.assert_variant_in_tenant(actor, variant)
        before = variant
        variant.status = VariantStatus.INACTIVE
        variant.updated_by = actor.user if hasattr(actor, "user") else None
        variant.save(update_fields=["status", "updated_by", "updated_at"])
        CatalogAudit.record_variant(variant=variant, actor=actor, tenant=tenant, event_code="catalog.variant_updated", before=before, request=request)
        return variant