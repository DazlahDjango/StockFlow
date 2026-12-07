# apps/suppliers/managers/supplier.py

from apps.suppliers.managers.base import SupplierManager as BaseSupplierManager
from apps.suppliers.querysets.supplier import SupplierQuerySet


class SupplierManager(BaseSupplierManager.from_queryset(SupplierQuerySet)):
    def get_queryset(self):
        return super().get_queryset()

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def purchasable(self, tenant=None):
        qs = self.get_queryset().purchasable()
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs

    def active_status(self, tenant=None):
        qs = self.get_queryset().active().active_status()
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs

    def blocked(self, tenant=None):
        qs = self.get_queryset().blocked()
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs

    def archived(self, tenant=None):
        qs = self.get_queryset().archived()
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs

    def draft(self, tenant=None):
        qs = self.get_queryset().draft()
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs

    def requiring_document_review(self, tenant=None):
        qs = self.get_queryset().active().requiring_document_review()
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs

    def requiring_bank_verification(self, tenant=None):
        qs = self.get_queryset().active().requiring_bank_verification()
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs

    def lookup(self, tenant=None):
        qs = self.get_queryset().for_lookup()
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs

    def export(self, tenant=None):
        qs = self.get_queryset().for_export()
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs

    def search_suppliers(self, term, tenant=None):
        qs = self.get_queryset().active().search_suppliers(term)
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs

    def by_code(self, code, tenant=None):
        qs = self.get_queryset().active().with_code(code)
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs.first()

    def by_email(self, email, tenant=None):
        qs = self.get_queryset().active().with_email(email)
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs.first()

    def by_tax_id(self, tax_id, tenant=None):
        qs = self.get_queryset().active().with_tax_id(tax_id)
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs.first()

    def code_exists(self, code, tenant, exclude_id=None):
        qs = self.get_queryset().for_tenant(tenant).with_code(code).active()
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.exists()

    def name_exists(self, name, tenant, exclude_id=None):
        qs = self.get_queryset().for_tenant(tenant).with_name(name).active()
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.exists()