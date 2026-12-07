# apps/suppliers/querysets/supplier_note.py

from apps.suppliers.constants import SupplierNoteVisibility
from apps.suppliers.querysets.base import SupplierScopedQuerySet


class SupplierNoteQuerySet(SupplierScopedQuerySet):
    def for_supplier(self, supplier):
        if supplier is None:
            return self.none()
        return self.filter(supplier=supplier)

    def for_supplier_ids(self, supplier_ids):
        if not supplier_ids:
            return self.none()
        return self.filter(supplier_id__in=list(supplier_ids))

    def with_visibility(self, visibility):
        if not visibility:
            return self
        if isinstance(visibility, (list, tuple, set, frozenset)):
            return self.filter(visibility__in=list(visibility))
        return self.filter(visibility=visibility)

    def internal(self):
        return self.filter(visibility=SupplierNoteVisibility.INTERNAL)

    def restricted(self):
        return self.filter(visibility=SupplierNoteVisibility.RESTRICTED)

    def finance(self):
        return self.filter(visibility=SupplierNoteVisibility.FINANCE)

    def pinned(self):
        return self.filter(is_pinned=True)

    def search_notes(self, term):
        return self.search(term, ("title", "body"))

    def active_for_supplier(self, supplier):
        return self.for_supplier(supplier).active()

    def with_supplier(self):
        return self.select_related("supplier")

    def with_relations(self):
        return self.with_tenant().with_supplier().with_creator().with_deleter()

    def ordered(self):
        return self.order_by("-is_pinned", "-created_at")