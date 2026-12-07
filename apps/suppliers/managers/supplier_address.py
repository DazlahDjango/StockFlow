# apps/suppliers/managers/supplier_address.py

from apps.suppliers.managers.base import SupplierManager
from apps.suppliers.querysets.supplier_address import SupplierAddressQuerySet


class SupplierAddressManager(SupplierManager.from_queryset(SupplierAddressQuerySet)):
    def get_queryset(self):
        return super().get_queryset()

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def for_supplier(self, supplier):
        return self.get_queryset().active().for_supplier(supplier)

    def default_for_type(self, supplier, address_type):
        return self.get_queryset().active_for_supplier(supplier).default_for_type(address_type).first()

    def has_default(self, supplier, address_type):
        return self.get_queryset().active_for_supplier(supplier).default_for_type(address_type).exists()

    def count_for_supplier(self, supplier):
        return self.get_queryset().active_for_supplier(supplier).count()