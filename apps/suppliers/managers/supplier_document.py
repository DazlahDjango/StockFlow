# apps/suppliers/managers/supplier_document.py

from apps.suppliers.constants import SupplierDocumentStatus
from apps.suppliers.managers.base import SupplierManager
from apps.suppliers.querysets.supplier_document import SupplierDocumentQuerySet


class SupplierDocumentManager(SupplierManager.from_queryset(SupplierDocumentQuerySet)):
    def get_queryset(self):
        return super().get_queryset()

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def for_supplier(self, supplier):
        return self.get_queryset().active().for_supplier(supplier)

    def pending_for_supplier(self, supplier):
        return self.get_queryset().active_for_supplier(supplier).pending()

    def approved_for_supplier(self, supplier):
        return self.get_queryset().active_for_supplier(supplier).approved()

    def expiring_within_days(self, days, tenant=None):
        qs = self.get_queryset().active().expiring_within_days(days)
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs

    def expired(self, tenant=None):
        qs = self.get_queryset().active().already_expired()
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs

    def has_approved_type(self, supplier, document_type):
        return self.get_queryset().active_for_supplier(supplier).with_type(document_type).approved().exists()

    def count_for_supplier(self, supplier):
        return self.get_queryset().active_for_supplier(supplier).count()

    def total_storage_bytes_for_supplier(self, supplier):
        from django.db.models import Sum
        result = self.get_queryset().active_for_supplier(supplier).aggregate(total=Sum("size_bytes"))
        return result.get("total") or 0