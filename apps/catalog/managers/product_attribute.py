# apps/catalog/managers/product_attribute.py

from django.db import models

from apps.catalog.querysets.product_attribute import ProductAttributeQuerySet, ProductAttributeValueQuerySet


class ProductAttributeManager(models.Manager.from_queryset(ProductAttributeQuerySet)):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)

    def for_tenant(self, tenant):
        if tenant is None:
            return self.get_queryset().none()
        return self.get_queryset().filter(tenant=tenant)

    def all_objects(self):
        return ProductAttributeQuerySet(self.model, using=self._db)

    def dead(self):
        return self.get_queryset().dead()

    def by_code(self, tenant, code):
        return self.for_tenant(tenant).by_code(code).first()

    def active(self, tenant):
        return self.for_tenant(tenant).active_attributes()

    def variant_attributes(self, tenant):
        return self.for_tenant(tenant).variant_attributes()

    def product_attributes(self, tenant):
        return self.for_tenant(tenant).product_attributes()

    def required(self, tenant):
        return self.for_tenant(tenant).required_attributes()

    def filterable(self, tenant):
        return self.for_tenant(tenant).filterable_attributes()


class ProductAttributeValueManager(models.Manager.from_queryset(ProductAttributeValueQuerySet)):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)

    def for_tenant(self, tenant):
        if tenant is None:
            return self.get_queryset().none()
        return self.get_queryset().filter(tenant=tenant)

    def all_objects(self):
        return ProductAttributeValueQuerySet(self.model, using=self._db)

    def dead(self):
        return self.get_queryset().dead()

    def for_product(self, tenant, product):
        return self.for_tenant(tenant).for_product(product)

    def for_variant(self, tenant, variant):
        return self.for_tenant(tenant).for_variant(variant)

    def for_attribute(self, tenant, attribute):
        return self.for_tenant(tenant).for_attribute(attribute)

    def by_attribute_code(self, tenant, code):
        return self.for_tenant(tenant).by_attribute_code(code)