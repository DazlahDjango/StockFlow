# apps/catalog/managers/category.py

from django.db import models

from apps.catalog.querysets.category import CategoryQuerySet


class CategoryManager(models.Manager.from_queryset(CategoryQuerySet)):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)

    def for_tenant(self, tenant):
        if tenant is None:
            return self.get_queryset().none()
        return self.get_queryset().filter(tenant=tenant)

    def all_objects(self):
        return CategoryQuerySet(self.model, using=self._db)

    def dead(self):
        return self.get_queryset().dead()

    def roots(self, tenant):
        return self.for_tenant(tenant).roots()

    def children_of(self, tenant, parent):
        return self.for_tenant(tenant).children_of(parent)

    def active(self, tenant):
        return self.for_tenant(tenant).active_categories()

    def by_slug(self, tenant, slug):
        return self.for_tenant(tenant).by_slug(slug).first()