# apps/catalog/querysets/category.py

from django.db.models import Count, Q

from apps.catalog.querysets.base import CatalogTenantQuerySet


class CategoryQuerySet(CatalogTenantQuerySet):
    def roots(self):
        return self.filter(parent__isnull=True)

    def children_of(self, parent):
        if parent is None:
            return self.roots()
        parent_id = parent.pk if hasattr(parent, "pk") else parent
        return self.filter(parent_id=parent_id)

    def descendants_of(self, category):
        category_id = category.pk if hasattr(category, "pk") else category
        return self.filter(path__startswith=f"{category_id}/")

    def ancestors_of(self, category):
        category_id = category.pk if hasattr(category, "pk") else category
        return self.filter(descendants__pk=category_id).distinct()

    def by_slug(self, slug):
        if not slug:
            return self.none()
        return self.filter(slug=slug)

    def active_categories(self):
        return self.filter(is_deleted=False, status="active")

    def with_product_counts(self):
        return self.annotate(product_count=Count("products", filter=Q(products__is_deleted=False)))

    def with_children_counts(self):
        return self.annotate(children_count=Count("children", filter=Q(children__is_deleted=False)))

    def search(self, term):
        if not term:
            return self
        term = term.strip()
        if not term:
            return self
        return self.filter(Q(name__icontains=term) | Q(slug__icontains=term) | Q(description__icontains=term))

    def ordered(self):
        return self.order_by("path", "name", "id")