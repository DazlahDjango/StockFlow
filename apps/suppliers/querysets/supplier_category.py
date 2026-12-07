# apps/suppliers/querysets/supplier_category.py

from apps.suppliers.querysets.base import SupplierScopedQuerySet


class SupplierCategoryQuerySet(SupplierScopedQuerySet):
    def with_parent(self, parent):
        if parent is None:
            return self.filter(parent__isnull=True)
        return self.filter(parent=parent)

    def roots(self):
        return self.filter(parent__isnull=True)

    def children_of(self, parent):
        if parent is None:
            return self.none()
        return self.filter(parent=parent)

    def with_name(self, name):
        if not name:
            return self.none()
        return self.filter(name__iexact=str(name).strip())

    def with_slug(self, slug):
        if not slug:
            return self.none()
        return self.filter(slug=str(slug).strip().lower())

    def search_categories(self, term):
        return self.search(term, ("name", "slug", "description"))

    def with_supplier_count(self):
        from django.db.models import Count, Q
        return self.annotate(supplier_count=Count("suppliers", filter=Q(suppliers__is_deleted=False), distinct=True))

    def with_relations(self):
        return self.with_tenant().with_creator().with_deleter()

    def ordered(self):
        return self.order_by("name")