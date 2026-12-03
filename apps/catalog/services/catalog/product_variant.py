# apps/catalog/services/catalog/product_variant.py

from django.db import transaction

from apps.catalog.access.assertions import CatalogAssertions
from apps.catalog.constants import CATALOG_DEFAULT_VARIANT_STATUS, VariantStatus
from apps.catalog.exceptions import ProductVariantNotFoundError
from apps.catalog.models import ProductVariant
from apps.catalog.services.audit import CatalogAudit
from apps.catalog.services.integrity.sku_registry import SkuRegistry
from apps.catalog.validators import validate_catalog_barcode, validate_catalog_name, validate_catalog_sku

__all__ = ["ProductVariantService"]


class ProductVariantService:
    @staticmethod
    @transaction.atomic
    def create_variant(*, actor, tenant, product, payload, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_variant.create")
        CatalogAssertions.assert_product_in_tenant(actor, product)
        name = validate_catalog_name(payload.get("name"))
        sku = validate_catalog_sku(payload.get("sku"))
        SkuRegistry.assert_variant_sku_available(tenant, sku)
        barcode = validate_catalog_barcode(payload.get("barcode"))
        SkuRegistry.assert_barcode_available(tenant, barcode)
        variant = ProductVariant.objects.create(
            tenant=tenant,
            product=product,
            name=name,
            sku=sku,
            barcode=barcode or "",
            status=payload.get("status", CATALOG_DEFAULT_VARIANT_STATUS),
            is_default=bool(payload.get("is_default", False)),
            is_stock_tracked=bool(payload.get("is_stock_tracked", product.is_stock_tracked)),
            cost_price=payload.get("cost_price", product.cost_price),
            sell_price=payload.get("sell_price", product.sell_price),
            weight=payload.get("weight", 0),
            length=payload.get("length", 0),
            width=payload.get("width", 0),
            height=payload.get("height", 0),
            display_order=payload.get("display_order", 0) or 0,
            attributes=payload.get("attributes"),
            metadata=payload.get("metadata"),
            created_by=actor.user if hasattr(actor, "user") else None,
            updated_by=actor.user if hasattr(actor, "user") else None,
        )
        SkuRegistry.claim_variant_sku(tenant, sku, variant)
        CatalogAudit.record_variant(variant=variant, actor=actor, tenant=tenant, event_code="catalog.variant_created", request=request)
        return variant

    @staticmethod
    @transaction.atomic
    def update_variant(*, actor, tenant, variant, payload, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_variant.update")
        CatalogAssertions.assert_variant_in_tenant(actor, variant)
        before = variant
        if "name" in payload:
            variant.name = validate_catalog_name(payload["name"])
        if "sku" in payload:
            sku = validate_catalog_sku(payload["sku"])
            if sku != variant.sku:
                SkuRegistry.assert_variant_sku_available(tenant, sku, exclude_pk=variant.pk)
                SkuRegistry.claim_variant_sku(tenant, sku, variant)
                variant.sku = sku
        if "barcode" in payload:
            barcode = validate_catalog_barcode(payload["barcode"])
            SkuRegistry.assert_barcode_available(tenant, barcode, exclude_pk=variant.pk)
            variant.barcode = barcode or ""
        for field in (
            "status",
            "is_default",
            "is_stock_tracked",
            "cost_price",
            "sell_price",
            "weight",
            "length",
            "width",
            "height",
            "display_order",
            "attributes",
            "metadata",
        ):
            if field in payload:
                setattr(variant, field, payload[field])
        variant.updated_by = actor.user if hasattr(actor, "user") else None
        variant.save()
        CatalogAudit.record_variant(variant=variant, actor=actor, tenant=tenant, event_code="catalog.variant_updated", before=before, request=request)
        return variant

    @staticmethod
    @transaction.atomic
    def archive_variant(*, actor, tenant, variant, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_variant.archive")
        CatalogAssertions.assert_variant_in_tenant(actor, variant)
        before = variant
        variant.status = VariantStatus.DISCONTINUED
        variant.updated_by = actor.user if hasattr(actor, "user") else None
        variant.save()
        CatalogAudit.record_variant(variant=variant, actor=actor, tenant=tenant, event_code="catalog.variant_archived", before=before, request=request)
        return variant

    @staticmethod
    @transaction.atomic
    def soft_delete_variant(*, actor, tenant, variant, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_variant.delete")
        CatalogAssertions.assert_variant_in_tenant(actor, variant)
        if variant.attribute_values.filter(is_deleted=False).exists():
            from apps.catalog.exceptions import ProductReferencedError
            raise ProductReferencedError(details={"variant_id": str(variant.pk), "reason": "attribute_values"})
        before = variant
        variant.soft_delete(by=actor.user if hasattr(actor, "user") else None)
        SkuRegistry.release_variant_sku(tenant, variant)
        CatalogAudit.record_variant(variant=variant, actor=actor, tenant=tenant, event_code="catalog.variant_deleted", before=before, request=request)
        return variant

    @staticmethod
    @transaction.atomic
    def restore_variant(*, actor, tenant, variant, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_variant.restore")
        CatalogAssertions.assert_variant_in_tenant(actor, variant)
        SkuRegistry.assert_variant_sku_available(tenant, variant.sku, exclude_pk=variant.pk)
        before = variant
        variant.restore()
        variant.updated_by = actor.user if hasattr(actor, "user") else None
        variant.save(update_fields=["updated_by", "updated_at"])
        SkuRegistry.claim_variant_sku(tenant, variant.sku, variant)
        CatalogAudit.record_variant(variant=variant, actor=actor, tenant=tenant, event_code="catalog.variant_restored", before=before, request=request)
        return variant

    @staticmethod
    def get_variant(*, actor, tenant, variant_id):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_variant.view")
        try:
            variant = ProductVariant.objects.for_tenant(tenant).filter(pk=variant_id).first()
        except (ValueError, TypeError):
            variant = None
        if variant is None:
            raise ProductVariantNotFoundError(details={"variant_id": str(variant_id)})
        return variant

    @staticmethod
    def list_variants(*, actor, tenant, filters=None, search=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_variant.view")
        qs = ProductVariant.objects.for_tenant(tenant)
        if filters:
            if filters.get("product"):
                qs = qs.for_product(filters["product"])
            if filters.get("status"):
                qs = qs.by_status(filters["status"])
            if filters.get("is_default") is not None:
                qs = qs.filter(is_default=bool(filters["is_default"]))
            if filters.get("is_stock_tracked") is not None:
                qs = qs.filter(is_stock_tracked=bool(filters["is_stock_tracked"]))
        if search:
            qs = qs.search(search)
        return qs.ordered()