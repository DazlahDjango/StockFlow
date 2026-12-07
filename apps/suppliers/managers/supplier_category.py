# apps/suppliers/managers/supplier_category.py

from apps.suppliers.managers.base import SupplierManager
from apps.suppliers.querysets.supplier_category import SupplierCategoryQuerySet


class SupplierCategoryManager(SupplierManager.from_queryset(SupplierCategoryQuerySet)):
    def get_queryset(self):
        return super().get_queryset()

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def roots(self, tenant=None):
        qs = self.get_queryset().active().roots()
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs

    def children_of(self, parent):
        return self.get_queryset().active().children_of(parent)

    def by_slug(self, slug, tenant=None):
        qs = self.get_queryset().active().with_slug(slug)
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs.first()

    def by_name(self, name, tenant=None):
        qs = self.get_queryset().active().with_name(name)
        if tenant is not None:
            qs = qs.for_tenant(tenant)
        return qs.first()

    def name_exists(self, name, tenant, exclude_id=None):
        qs = self.get_queryset().for_tenant(tenant).active().with_name(name)
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.exists()

    def slug_exists(self, slug, tenant, exclude_id=None):
        qs = self.get_queryset().for_tenant(tenant).active().with_slug(slug)
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.exists()