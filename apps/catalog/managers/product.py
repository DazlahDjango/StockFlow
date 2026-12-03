# apps/catalog/managers/product.py

from django.db import models

from apps.catalog.querysets.product import ProductQuerySet


class ProductManager(models.Manager.from_queryset(ProductQuerySet)):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)

    def for_tenant(self, tenant):
        if tenant is None:
            return self.get_queryset().none()
        return self.get_queryset().filter(tenant=tenant)

    def all_objects(self):
        return ProductQuerySet(self.model, using=self._db)

    def dead(self):
        return self.get_queryset().dead()

    def active(self, tenant):
        return self.for_tenant(tenant).active_products()

    def by_sku(self, tenant, sku):
        return self.for_tenant(tenant).by_sku(sku).first()

    def by_slug(self, tenant, slug):
        return self.for_tenant(tenant).by_slug(slug).first()

    def by_barcode(self, tenant, barcode):
        return self.for_tenant(tenant).by_barcode(barcode).first()

    def in_category(self, tenant, category):
        return self.for_tenant(tenant).in_category(category)

    def stock_tracked(self, tenant):
        return self.for_tenant(tenant).stock_tracked()

    def purchasable(self, tenant):
        return self.for_tenant(tenant).purchasable()

    def sellable(self, tenant):
        return self.for_tenant(tenant).sellable()

    def search(self, tenant, term):
        return self.for_tenant(tenant).search(term)