# apps/catalog/managers/product_variant.py

from django.db import models

from apps.catalog.querysets.product_variant import ProductVariantQuerySet


class ProductVariantManager(models.Manager.from_queryset(ProductVariantQuerySet)):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)

    def for_tenant(self, tenant):
        if tenant is None:
            return self.get_queryset().none()
        return self.get_queryset().filter(tenant=tenant)

    def all_objects(self):
        return ProductVariantQuerySet(self.model, using=self._db)

    def dead(self):
        return self.get_queryset().dead()

    def by_sku(self, tenant, sku):
        return self.for_tenant(tenant).by_sku(sku).first()

    def by_barcode(self, tenant, barcode):
        return self.for_tenant(tenant).by_barcode(barcode).first()

    def for_product(self, tenant, product):
        return self.for_tenant(tenant).for_product(product)

    def active(self, tenant):
        return self.for_tenant(tenant).active_variants()

    def default_variants(self, tenant):
        return self.for_tenant(tenant).default_variants()

    def stock_tracked(self, tenant):
        return self.for_tenant(tenant).stock_tracked()