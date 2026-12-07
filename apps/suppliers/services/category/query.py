# apps/suppliers/services/category/query.py

from apps.suppliers.exceptions import SupplierCategoryNotFoundError
from apps.suppliers.models import SupplierCategory
from apps.suppliers.services.permissions import assert_can_manage_categories

__all__ = [
    "get_category",
    "get_category_tree",
    "list_categories",
    "list_category_children",
    "list_category_roots",
    "search_categories",
]


def get_category(*, context, category_id, include_deleted=False):
    assert_can_manage_categories(context)
    qs = SupplierCategory.objects.for_tenant(context.tenant)
    if not include_deleted:
        qs = qs.active()
    category = qs.filter(pk=category_id).first()
    if category is None:
        raise SupplierCategoryNotFoundError(details={"category_id": str(category_id)})
    return category


def list_categories(*, context, include_deleted=False):
    assert_can_manage_categories(context)
    if include_deleted:
        return SupplierCategory.objects.for_tenant(context.tenant).all_objects.filter(is_deleted=True).ordered()
    return SupplierCategory.objects.for_tenant(context.tenant).active().ordered()


def list_category_roots(*, context):
    assert_can_manage_categories(context)
    return SupplierCategory.objects.roots(context.tenant).ordered()


def list_category_children(*, context, parent):
    assert_can_manage_categories(context)
    if parent is None:
        raise SupplierCategoryNotFoundError(details={"reason": "parent_required"})
    return SupplierCategory.objects.children_of(parent).ordered()


def search_categories(*, context, term, limit=25):
    assert_can_manage_categories(context)
    qs = SupplierCategory.objects.for_tenant(context.tenant).active().search_categories(term)
    return list(qs[: max(int(limit or 25), 1)])


def get_category_tree(*, context):
    assert_can_manage_categories(context)
    qs = list(SupplierCategory.objects.for_tenant(context.tenant).active().with_supplier_count().ordered())
    by_id = {c.pk: {"category": c, "children": []} for c in qs}
    roots = []
    for c in qs:
        node = by_id[c.pk]
        parent_id = c.parent_id
        if parent_id and parent_id in by_id:
            by_id[parent_id]["children"].append(node)
        else:
            roots.append(node)
    return roots