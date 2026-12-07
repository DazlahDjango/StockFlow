# apps/suppliers/managers/supplier_bank_account.py

from apps.suppliers.managers.base import SupplierManager
from apps.suppliers.querysets.supplier_bank_account import SupplierBankAccountQuerySet


class SupplierBankAccountManager(SupplierManager.from_queryset(SupplierBankAccountQuerySet)):
    def get_queryset(self):
        return super().get_queryset()

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def for_supplier(self, supplier):
        return self.get_queryset().active().for_supplier(supplier)

    def primary_for_supplier(self, supplier):
        return self.get_queryset().active_for_supplier(supplier).primary().first()

    def verified_for_supplier(self, supplier):
        return self.get_queryset().active_for_supplier(supplier).verified()

    def unverified(self, tenant=None):
        qs = self.get_queryset().active().unverified()
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs

    def has_primary(self, supplier):
        return self.get_queryset().active_for_supplier(supplier).primary().exists()

    def has_verified(self, supplier):
        return self.get_queryset().active_for_supplier(supplier).verified().exists()

    def count_for_supplier(self, supplier):
        return self.get_queryset().active_for_supplier(supplier).count()

    def account_number_exists(self, account_number, tenant, supplier=None, exclude_id=None):
        qs = self.get_queryset().for_tenant(tenant).active().filter(account_number=str(account_number).strip())
        if supplier is not None:
            qs = qs.for_supplier(supplier)
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.exists()