# apps/suppliers/managers/supplier_contact.py

from apps.suppliers.managers.base import SupplierManager
from apps.suppliers.querysets.supplier_contact import SupplierContactQuerySet


class SupplierContactManager(SupplierManager.from_queryset(SupplierContactQuerySet)):
    def get_queryset(self):
        return super().get_queryset()

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def for_supplier(self, supplier):
        return self.get_queryset().active().for_supplier(supplier)

    def primary_for_supplier(self, supplier):
        return self.get_queryset().primary_for_supplier(supplier).first()

    def active_for_supplier(self, supplier):
        return self.get_queryset().active_for_supplier(supplier)

    def email_exists(self, email, tenant, supplier=None, exclude_id=None):
        qs = self.get_queryset().for_tenant(tenant).active().with_email(email)
        if supplier is not None:
            qs = qs.for_supplier(supplier)
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.exists()

    def has_primary(self, supplier):
        return self.get_queryset().active_for_supplier(supplier).primary().exists()

    def count_for_supplier(self, supplier):
        return self.get_queryset().active_for_supplier(supplier).count()