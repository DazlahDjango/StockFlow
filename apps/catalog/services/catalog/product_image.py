# apps/catalog/services/catalog/product_image.py

from django.db import transaction

from apps.catalog.access.assertions import CatalogAssertions
from apps.catalog.constants import CATALOG_MAX_IMAGES_PER_PRODUCT
from apps.catalog.exceptions import PrimaryImageConflictError, ProductImageLimitError, ProductImageNotFoundError
from apps.catalog.models import ProductImage
from apps.catalog.services.audit import CatalogAudit
from apps.catalog.validators import validate_image_alt, validate_image_url

__all__ = ["ProductImageService"]


class ProductImageService:
    @staticmethod
    def _enforce_image_limit(tenant, product, *, exclude_pk=None):
        qs = ProductImage.objects.all_objects().for_tenant(tenant).for_product(product).filter(is_deleted=False)
        if exclude_pk is not None:
            qs = qs.exclude(pk=exclude_pk)
        if qs.count() >= CATALOG_MAX_IMAGES_PER_PRODUCT:
            raise ProductImageLimitError(details={"product_id": str(product.pk), "limit": CATALOG_MAX_IMAGES_PER_PRODUCT})

    @staticmethod
    def _clear_other_primary(tenant, product, *, keep_pk=None):
        qs = ProductImage.objects.all_objects().for_tenant(tenant).for_product(product).filter(is_deleted=False, is_primary=True)
        if keep_pk is not None:
            qs = qs.exclude(pk=keep_pk)
        qs.update(is_primary=False)

    @staticmethod
    @transaction.atomic
    def add_image(*, actor, tenant, product, payload, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_image.create")
        CatalogAssertions.assert_product_in_tenant(actor, product)
        ProductImageService._enforce_image_limit(tenant, product)
        url = validate_image_url(payload.get("url"))
        alt_text = validate_image_alt(payload.get("alt_text")) or ""
        is_primary = bool(payload.get("is_primary", False))
        variant = payload.get("variant")
        if variant is not None:
            CatalogAssertions.assert_variant_in_tenant(actor, variant)
            CatalogAssertions.assert_variant_belongs_to_product(variant, product)
        if is_primary:
            ProductImageService._clear_other_primary(tenant, product)
        image = ProductImage.objects.create(
            tenant=tenant,
            product=product,
            variant=variant,
            url=url,
            alt_text=alt_text,
            role=payload.get("role", "gallery"),
            display_order=payload.get("display_order", 0) or 0,
            is_primary=is_primary,
            width=payload.get("width", 0) or 0,
            height=payload.get("height", 0) or 0,
            file_size=payload.get("file_size", 0) or 0,
            checksum=payload.get("checksum", "") or "",
            metadata=payload.get("metadata"),
            created_by=actor.user if hasattr(actor, "user") else None,
            updated_by=actor.user if hasattr(actor, "user") else None,
        )
        CatalogAudit.record_image(image=image, actor=actor, tenant=tenant, event_code="catalog.image_added", request=request)
        return image

    @staticmethod
    @transaction.atomic
    def update_image(*, actor, tenant, image, payload, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_image.update")
        CatalogAssertions.assert_image_in_tenant(actor, image)
        before = image
        if "url" in payload:
            image.url = validate_image_url(payload["url"])
        if "alt_text" in payload:
            image.alt_text = validate_image_alt(payload["alt_text"]) or ""
        if "role" in payload:
            image.role = payload["role"]
        if "display_order" in payload:
            image.display_order = payload["display_order"] or 0
        if "width" in payload:
            image.width = payload["width"] or 0
        if "height" in payload:
            image.height = payload["height"] or 0
        if "file_size" in payload:
            image.file_size = payload["file_size"] or 0
        if "checksum" in payload:
            image.checksum = payload["checksum"] or ""
        if "metadata" in payload:
            image.metadata = payload["metadata"]
        if "is_primary" in payload:
            is_primary = bool(payload["is_primary"])
            if is_primary:
                ProductImageService._clear_other_primary(tenant, image.product, keep_pk=image.pk)
            image.is_primary = is_primary
        image.updated_by = actor.user if hasattr(actor, "user") else None
        image.save()
        CatalogAudit.record_image(image=image, actor=actor, tenant=tenant, event_code="catalog.image_updated", before=before, request=request)
        return image

    @staticmethod
    @transaction.atomic
    def set_primary_image(*, actor, tenant, image, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_image.set_primary")
        CatalogAssertions.assert_image_in_tenant(actor, image)
        if image.is_deleted:
            raise ProductImageNotFoundError(details={"image_id": str(image.pk)})
        before = image
        ProductImageService._clear_other_primary(tenant, image.product, keep_pk=image.pk)
        image.is_primary = True
        image.role = "primary"
        image.updated_by = actor.user if hasattr(actor, "user") else None
        image.save()
        CatalogAudit.record_image(image=image, actor=actor, tenant=tenant, event_code="catalog.image_primary_set", before=before, request=request)
        return image

    @staticmethod
    @transaction.atomic
    def remove_image(*, actor, tenant, image, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_image.delete")
        CatalogAssertions.assert_image_in_tenant(actor, image)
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

    @staticmethod
    def get_image(*, actor, tenant, image_id):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_image.view")
        try:
            image = ProductImage.objects.for_tenant(tenant).filter(pk=image_id).first()
        except (ValueError, TypeError):
            image = None
        if image is None:
            raise ProductImageNotFoundError(details={"image_id": str(image_id)})
        return image

    @staticmethod
    def list_images(*, actor, tenant, filters=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_image.view")
        qs = ProductImage.objects.for_tenant(tenant)
        if filters:
            if filters.get("product"):
                qs = qs.for_product(filters["product"])
            if filters.get("variant"):
                qs = qs.for_variant(filters["variant"])
            if filters.get("role"):
                qs = qs.by_role(filters["role"])
            if filters.get("is_primary") is not None:
                qs = qs.filter(is_primary=bool(filters["is_primary"]))
        return qs.ordered()