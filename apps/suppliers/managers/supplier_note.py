# apps/suppliers/managers/supplier_note.py

from apps.suppliers.managers.base import SupplierManager
from apps.suppliers.querysets.supplier_note import SupplierNoteQuerySet


class SupplierNoteManager(SupplierManager.from_queryset(SupplierNoteQuerySet)):
    def get_queryset(self):
        return super().get_queryset()

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def for_supplier(self, supplier):
        return self.get_queryset().active().for_supplier(supplier)

    def pinned_for_supplier(self, supplier):
        return self.get_queryset().active_for_supplier(supplier).pinned()

    def visible_to_visibility(self, supplier, visibility):
        return self.get_queryset().active_for_supplier(supplier).with_visibility(visibility)

    def count_for_supplier(self, supplier):
        return self.get_queryset().active_for_supplier(supplier).count()