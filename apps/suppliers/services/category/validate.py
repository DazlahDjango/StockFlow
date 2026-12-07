# apps/suppliers/services/category/validate.py

from apps.suppliers.exceptions import (
    SupplierCategoryDeleteProtectedError,
    SupplierCategoryHierarchyError,
    SupplierCategoryNotFoundError,
    SupplierCategorySlugConflictError,
    SupplierValidationError,
)
from apps.suppliers.models import SupplierCategory
from apps.suppliers.validators import (
    normalize_slug,
    validate_category_description,
    validate_category_name,
    validate_category_slug,
)

__all__ = [
    "ensure_category_slug_available",
    "validate_category_delete",
    "validate_category_payload",
    "validate_category_parent",
]


def ensure_category_slug_available(*, tenant, slug, exclude_id=None):
    normalized = normalize_slug(slug or "")
    qs = SupplierCategory.objects.for_tenant(tenant).active().with_slug(normalized)
    if exclude_id is not None:
        qs = qs.exclude(pk=exclude_id)
    if qs.exists():
        raise SupplierCategorySlugConflictError(details={"slug": normalized})
    return normalized


def validate_category_payload(*, tenant, payload, instance=None):
    data = dict(payload or {})
    data["name"] = validate_category_name(data.get("name") or getattr(instance, "name", ""))
    slug = data.get("slug") or getattr(instance, "slug", None) or normalize_slug(data["name"])
    data["slug"] = validate_category_slug(slug)
    ensure_category_slug_available(tenant=tenant, slug=data["slug"], exclude_id=getattr(instance, "pk", None))
    if "description" in data:
        data["description"] = validate_category_description(data["description"])
    return data


def _walk_ancestors(category, *, max_depth=64):
    seen = set()
    node = category
    depth = 0
    while node is not None and depth < max_depth:
        yield node
        if node.pk in seen:
            raise SupplierCategoryHierarchyError(details={"reason": "cycle_detected"})
        seen.add(node.pk)
        node = node.parent
        depth += 1


def validate_category_parent(*, tenant, category=None, parent=None):
    if parent is None:
        return None
    if parent.tenant_id != getattr(tenant, "pk", None):
        raise SupplierCategoryHierarchyError(details={"reason": "parent_tenant_mismatch"})
    if parent.is_deleted:
        raise SupplierCategoryHierarchyError(details={"reason": "parent_deleted"})
    if category is not None and parent.pk == category.pk:
        raise SupplierCategoryHierarchyError(details={"reason": "self_parent"})
    if category is not None:
        for ancestor in _walk_ancestors(parent):
            if ancestor.pk == category.pk:
                raise SupplierCategoryHierarchyError(details={"reason": "cycle_detected"})
    return parent


def validate_category_delete(*, category):
    if category is None:
        raise SupplierCategoryNotFoundError(details={"reason": "category_missing"})
    if category.children.active().exists():
        raise SupplierCategoryDeleteProtectedError(details={"reason": "has_children", "category_id": str(category.pk)})
    if category.suppliers.active().exists():
        raise SupplierCategoryDeleteProtectedError(details={"reason": "has_suppliers", "category_id": str(category.pk)})
    return True