# apps/catalog/managers/base.py

from django.db import models

from apps.catalog.querysets.base import CatalogQuerySet, CatalogSoftDeleteQuerySet, CatalogTenantQuerySet


class CatalogManager(models.Manager.from_queryset(CatalogQuerySet)):
    pass


class CatalogSoftDeleteManager(models.Manager.from_queryset(CatalogSoftDeleteQuerySet)):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class CatalogTenantManager(models.Manager.from_queryset(CatalogTenantQuerySet)):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)

    def for_tenant(self, tenant):
        if tenant is None:
            return self.get_queryset().none()
        return self.get_queryset().filter(tenant=tenant)

    def all_objects(self):
        return CatalogTenantQuerySet(self.model, using=self._db)

    def dead(self):
        return self.get_queryset().dead()

    def with_deleted(self):
        return CatalogTenantQuerySet(self.model, using=self._db)