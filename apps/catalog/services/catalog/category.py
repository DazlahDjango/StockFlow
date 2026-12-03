# apps/catalog/services/catalog/category.py

from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.catalog.access.assertions import CatalogAssertions
from apps.catalog.constants import CATALOG_DEFAULT_CATEGORY_DEPTH, CATALOG_SLUG_MAX_LENGTH, CatalogStatus
from apps.catalog.exceptions import CategoryHasChildrenError, CategoryHasProductsError, CategoryNotFoundError, SlugAlreadyExistsError
from apps.catalog.models import Category
from apps.catalog.services.audit import CatalogAudit
from apps.catalog.validators import validate_catalog_name, validate_catalog_slug

__all__ = ["CategoryService"]


class CategoryService:
    @staticmethod
    def _ensure_unique_slug(tenant, slug, *, exclude_pk=None):
        qs = Category.objects.for_tenant(tenant).by_slug(slug)
        if exclude_pk is not None:
            qs = qs.exclude(pk=exclude_pk)
        existing = qs.first()
        CatalogAssertions.assert_slug_available(existing)
        return slug

    @staticmethod
    def _resolve_slug(payload, *, fallback_name=None):
        slug = payload.get("slug")
        if slug:
            return validate_catalog_slug(slug)
        if fallback_name:
            return validate_catalog_slug(slugify(fallback_name)[:CATALOG_SLUG_MAX_LENGTH])
        return None

    @staticmethod
    def _resolve_depth(parent):
        if parent is None:
            return 0
        return (parent.depth or 0) + 1

    @staticmethod
    @transaction.atomic
    def create_category(*, actor, tenant, payload, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.category.create")
        name = validate_catalog_name(payload.get("name"))
        slug = CategoryService._resolve_slug(payload, fallback_name=name)
        CategoryService._ensure_unique_slug(tenant, slug)
        parent = payload.get("parent")
        CatalogAssertions.assert_category_not_own_parent(None, parent)
        CatalogAssertions.assert_no_category_cycle(None, parent)
        depth = CategoryService._resolve_depth(parent)
        CatalogAssertions.assert_category_depth_allowed(depth, CATALOG_DEFAULT_CATEGORY_DEPTH)
        if parent is not None:
            CatalogAssertions.assert_category_in_tenant(actor, parent)
        category = Category.objects.create(
            tenant=tenant,
            name=name,
            slug=slug,
            description=payload.get("description", "") or "",
            parent=parent,
            status=payload.get("status", CatalogStatus.DRAFT),
            display_order=payload.get("display_order", 0) or 0,
            is_featured=payload.get("is_featured", False),
            metadata=payload.get("metadata"),
            created_by=actor.user if hasattr(actor, "user") else None,
            updated_by=actor.user if hasattr(actor, "user") else None,
        )
        CatalogAudit.record_category(category=category, actor=actor, tenant=tenant, event_code="catalog.category_created", request=request)
        return category

    @staticmethod
    @transaction.atomic
    def update_category(*, actor, tenant, category, payload, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.category.update")
        CatalogAssertions.assert_category_in_tenant(actor, category)
        before = category
        name = payload.get("name")
        if name is not None:
            category.name = validate_catalog_name(name)
        slug = payload.get("slug")
        if slug is not None:
            slug = validate_catalog_slug(slug)
            CategoryService._ensure_unique_slug(tenant, slug, exclude_pk=category.pk)
            category.slug = slug
        parent_supplied = "parent" in payload
        if parent_supplied:
            parent = payload.get("parent")
            CatalogAssertions.assert_category_not_own_parent(category, parent)
            CatalogAssertions.assert_no_category_cycle(category, parent)
            depth = CategoryService._resolve_depth(parent)
            CatalogAssertions.assert_category_depth_allowed(depth, CATALOG_DEFAULT_CATEGORY_DEPTH)
            if parent is not None:
                CatalogAssertions.assert_category_in_tenant(actor, parent)
            category.parent = parent
        if "description" in payload:
            category.description = payload.get("description") or ""
        if "status" in payload:
            category.status = payload["status"]
        if "display_order" in payload:
            category.display_order = payload["display_order"] or 0
        if "is_featured" in payload:
            category.is_featured = bool(payload["is_featured"])
        if "metadata" in payload:
            category.metadata = payload["metadata"]
        category.updated_by = actor.user if hasattr(actor, "user") else None
        category.save()
        CatalogAudit.record_category(category=category, actor=actor, tenant=tenant, event_code="catalog.category_updated", before=before, request=request)
        return category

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
        category.save()
        CatalogAudit.record_category(category=category, actor=actor, tenant=tenant, event_code="catalog.category_archived", before=before, request=request)
        return category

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
    def restore_category(*, actor, tenant, category, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.category.restore")
        CatalogAssertions.assert_category_in_tenant(actor, category)
        before = category
        category.restore()
        category.updated_by = actor.user if hasattr(actor, "user") else None
        category.save(update_fields=["updated_by", "updated_at"])
        CatalogAudit.record_category(category=category, actor=actor, tenant=tenant, event_code="catalog.category_restored", before=before, request=request)
        return category

    @staticmethod
    def get_category(*, actor, tenant, category_id):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.category.view")
        try:
            category = Category.objects.for_tenant(tenant).filter(pk=category_id).first()
        except (ValueError, TypeError):
            category = None
        if category is None:
            raise CategoryNotFoundError(details={"category_id": str(category_id)})
        return category

    @staticmethod
    def list_categories(*, actor, tenant, filters=None, search=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.category.view")
        qs = Category.objects.for_tenant(tenant)
        if filters:
            if filters.get("parent") is not None:
                qs = qs.children_of(filters["parent"])
            if filters.get("status"):
                qs = qs.filter(status=filters["status"])
            if filters.get("is_featured") is not None:
                qs = qs.filter(is_featured=bool(filters["is_featured"]))
        if search:
            qs = qs.search(search)
        return qs.ordered()