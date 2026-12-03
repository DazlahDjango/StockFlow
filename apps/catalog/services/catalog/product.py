# apps/catalog/services/catalog/product.py

from django.db import transaction
from django.utils.text import slugify

from apps.catalog.access.assertions import CatalogAssertions
from apps.catalog.constants import (
    CATALOG_DEFAULT_LOW_STOCK_THRESHOLD,
    CATALOG_DEFAULT_PRODUCT_TYPE,
    CATALOG_DEFAULT_REORDER_POINT,
    CATALOG_DEFAULT_REORDER_QUANTITY,
    CATALOG_DEFAULT_STATUS,
    CATALOG_SLUG_MAX_LENGTH,
    CatalogStatus,
    ProductLifecycleStage,
)
from apps.catalog.exceptions import (
    CategoryHasProductsError,
    ProductHasVariantsError,
    ProductNotFoundError,
    ProductReferencedError,
)
from apps.catalog.models import Product
from apps.catalog.services.audit import CatalogAudit
from apps.catalog.services.integrity.sku_registry import SkuRegistry
from apps.catalog.validators import validate_catalog_barcode, validate_catalog_name, validate_catalog_sku, validate_catalog_slug

__all__ = ["ProductService"]


class ProductService:
    @staticmethod
    def _resolve_slug(payload, *, fallback_name=None):
        slug = payload.get("slug")
        if slug:
            return validate_catalog_slug(slug)
        if fallback_name:
            return validate_catalog_slug(slugify(fallback_name)[:CATALOG_SLUG_MAX_LENGTH])
        return None

    @staticmethod
    def _ensure_unique_slug(tenant, slug, *, exclude_pk=None):
        qs = Product.objects.all_objects().for_tenant(tenant).by_slug(slug)
        if exclude_pk is not None:
            qs = qs.exclude(pk=exclude_pk)
        CatalogAssertions.assert_slug_available(qs.first())
        return slug

    @staticmethod
    @transaction.atomic
    def create_product(*, actor, tenant, payload, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product.create")
        name = validate_catalog_name(payload.get("name"))
        sku = validate_catalog_sku(payload.get("sku"))
        SkuRegistry.assert_product_sku_available(tenant, sku)
        slug = ProductService._resolve_slug(payload, fallback_name=name)
        ProductService._ensure_unique_slug(tenant, slug)
        barcode = validate_catalog_barcode(payload.get("barcode"))
        SkuRegistry.assert_barcode_available(tenant, barcode)
        category = payload.get("category")
        if category is not None:
            CatalogAssertions.assert_category_in_tenant(actor, category)
        unit_of_measure = payload.get("unit_of_measure")
        if unit_of_measure is not None:
            CatalogAssertions.assert_unit_of_measure_in_tenant(actor, unit_of_measure)
        product = Product.objects.create(
            tenant=tenant,
            name=name,
            slug=slug,
            sku=sku,
            barcode=barcode or "",
            short_description=payload.get("short_description", "") or "",
            description=payload.get("description", "") or "",
            category=category,
            unit_of_measure=unit_of_measure,
            product_type=payload.get("product_type", CATALOG_DEFAULT_PRODUCT_TYPE),
            status=payload.get("status", CATALOG_DEFAULT_STATUS),
            lifecycle_stage=payload.get("lifecycle_stage", ProductLifecycleStage.NEW),
            is_stock_tracked=bool(payload.get("is_stock_tracked", True)),
            is_purchasable=bool(payload.get("is_purchasable", True)),
            is_sellable=bool(payload.get("is_sellable", True)),
            is_featured=bool(payload.get("is_featured", False)),
            low_stock_threshold=payload.get("low_stock_threshold", CATALOG_DEFAULT_LOW_STOCK_THRESHOLD),
            reorder_point=payload.get("reorder_point", CATALOG_DEFAULT_REORDER_POINT),
            reorder_quantity=payload.get("reorder_quantity", CATALOG_DEFAULT_REORDER_QUANTITY),
            cost_price=payload.get("cost_price", 0),
            sell_price=payload.get("sell_price", 0),
            currency=payload.get("currency", "") or "",
            weight=payload.get("weight", 0),
            length=payload.get("length", 0),
            width=payload.get("width", 0),
            height=payload.get("height", 0),
            tags=payload.get("tags"),
            metadata=payload.get("metadata"),
            created_by=actor.user if hasattr(actor, "user") else None,
            updated_by=actor.user if hasattr(actor, "user") else None,
        )
        SkuRegistry.claim_product_sku(tenant, sku, product)
        CatalogAudit.record_product(product=product, actor=actor, tenant=tenant, event_code="catalog.product_created", request=request)
        return product

    @staticmethod
    @transaction.atomic
    def update_product(*, actor, tenant, product, payload, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product.update")
        CatalogAssertions.assert_product_in_tenant(actor, product)
        CatalogAssertions.assert_product_mutable(product)
        before = product
        if "name" in payload:
            product.name = validate_catalog_name(payload["name"])
        if "sku" in payload:
            sku = validate_catalog_sku(payload["sku"])
            if sku != product.sku:
                SkuRegistry.assert_product_sku_available(tenant, sku, exclude_pk=product.pk)
                SkuRegistry.claim_product_sku(tenant, sku, product)
                product.sku = sku
        if "slug" in payload:
            slug = validate_catalog_slug(payload["slug"])
            ProductService._ensure_unique_slug(tenant, slug, exclude_pk=product.pk)
            product.slug = slug
        if "barcode" in payload:
            barcode = validate_catalog_barcode(payload["barcode"])
            SkuRegistry.assert_barcode_available(tenant, barcode, exclude_pk=product.pk)
            product.barcode = barcode or ""
        if "category" in payload:
            category = payload["category"]
            if category is not None:
                CatalogAssertions.assert_category_in_tenant(actor, category)
            product.category = category
        if "unit_of_measure" in payload:
            unit_of_measure = payload["unit_of_measure"]
            if unit_of_measure is not None:
                CatalogAssertions.assert_unit_of_measure_in_tenant(actor, unit_of_measure)
            product.unit_of_measure = unit_of_measure
        for field in (
            "short_description",
            "description",
            "product_type",
            "status",
            "lifecycle_stage",
            "is_stock_tracked",
            "is_purchasable",
            "is_sellable",
            "is_featured",
            "low_stock_threshold",
            "reorder_point",
            "reorder_quantity",
            "cost_price",
            "sell_price",
            "currency",
            "weight",
            "length",
            "width",
            "height",
            "tags",
            "metadata",
        ):
            if field in payload:
                setattr(product, field, payload[field])
        product.updated_by = actor.user if hasattr(actor, "user") else None
        product.save()
        CatalogAudit.record_product(product=product, actor=actor, tenant=tenant, event_code="catalog.product_updated", before=before, request=request)
        return product

    @staticmethod
    @transaction.atomic
    def publish_product(*, actor, tenant, product, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product.publish")
        CatalogAssertions.assert_product_in_tenant(actor, product)
        before = product
        product.status = CatalogStatus.ACTIVE
        product.lifecycle_stage = ProductLifecycleStage.ACTIVE
        product.updated_by = actor.user if hasattr(actor, "user") else None
        product.save()
        CatalogAudit.record_product(product=product, actor=actor, tenant=tenant, event_code="catalog.product_published", before=before, request=request)
        return product

    @staticmethod
    @transaction.atomic
    def discontinue_product(*, actor, tenant, product, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product.discontinue")
        CatalogAssertions.assert_product_in_tenant(actor, product)
        before = product
        product.lifecycle_stage = ProductLifecycleStage.DISCONTINUED
        product.is_sellable = False
        product.is_purchasable = False
        product.updated_by = actor.user if hasattr(actor, "user") else None
        product.save()
        CatalogAudit.record_product(product=product, actor=actor, tenant=tenant, event_code="catalog.product_discontinued", before=before, request=request)
        return product

    @staticmethod
    @transaction.atomic
    def archive_product(*, actor, tenant, product, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product.archive")
        CatalogAssertions.assert_product_in_tenant(actor, product)
        before = product
        product.status = CatalogStatus.ARCHIVED
        product.updated_by = actor.user if hasattr(actor, "user") else None
        product.save()
        CatalogAudit.record_product(product=product, actor=actor, tenant=tenant, event_code="catalog.product_archived", before=before, request=request)
        return product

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
    def restore_product(*, actor, tenant, product, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product.restore")
        CatalogAssertions.assert_product_in_tenant(actor, product)
        SkuRegistry.assert_product_sku_available(tenant, product.sku, exclude_pk=product.pk)
        before = product
        product.restore()
        product.updated_by = actor.user if hasattr(actor, "user") else None
        product.save(update_fields=["updated_by", "updated_at"])
        SkuRegistry.claim_product_sku(tenant, product.sku, product)
        CatalogAudit.record_product(product=product, actor=actor, tenant=tenant, event_code="catalog.product_restored", before=before, request=request)
        return product

    @staticmethod
    def get_product(*, actor, tenant, product_id):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product.view")
        try:
            product = Product.objects.for_tenant(tenant).filter(pk=product_id).first()
        except (ValueError, TypeError):
            product = None
        if product is None:
            raise ProductNotFoundError(details={"product_id": str(product_id)})
        return product

    @staticmethod
    def list_products(*, actor, tenant, filters=None, search=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product.view")
        qs = Product.objects.for_tenant(tenant)
        if filters:
            if filters.get("category"):
                qs = qs.in_category(filters["category"])
            if filters.get("category_ids"):
                qs = qs.in_categories(filters["category_ids"])
            if filters.get("status"):
                qs = qs.filter(status=filters["status"])
            if filters.get("product_type"):
                qs = qs.by_product_type(filters["product_type"])
            if filters.get("lifecycle_stage"):
                qs = qs.by_lifecycle_stage(filters["lifecycle_stage"])
            if filters.get("is_stock_tracked") is not None:
                qs = qs.filter(is_stock_tracked=bool(filters["is_stock_tracked"]))
            if filters.get("is_purchasable") is not None:
                qs = qs.filter(is_purchasable=bool(filters["is_purchasable"]))
            if filters.get("is_sellable") is not None:
                qs = qs.filter(is_sellable=bool(filters["is_sellable"]))
        if search:
            qs = qs.search(search)
        return qs.ordered()