# apps/catalog/managers/product_image.py

from django.db import models

from apps.catalog.querysets.product_image import ProductImageQuerySet


class ProductImageManager(models.Manager.from_queryset(ProductImageQuerySet)):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)

    def for_tenant(self, tenant):
        if tenant is None:
            return self.get_queryset().none()
        return self.get_queryset().filter(tenant=tenant)

    def all_objects(self):
        return ProductImageQuerySet(self.model, using=self._db)

    def dead(self):
        return self.get_queryset().dead()

    def for_product(self, tenant, product):
        return self.for_tenant(tenant).for_product(product)

    def for_variant(self, tenant, variant):
        return self.for_tenant(tenant).for_variant(variant)

    def by_role(self, tenant, role):
        return self.for_tenant(tenant).by_role(role)

    def primary_images(self, tenant):
        return self.for_tenant(tenant).primary_images()

    def gallery_images(self, tenant):
        return self.for_tenant(tenant).gallery_images()

    def active(self, tenant):
        return self.for_tenant(tenant).active_images()