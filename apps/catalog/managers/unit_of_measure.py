# apps/catalog/managers/unit_of_measure.py

from django.db import models

from apps.catalog.querysets.unit_of_measure import UnitOfMeasureQuerySet


class UnitOfMeasureManager(models.Manager.from_queryset(UnitOfMeasureQuerySet)):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)

    def for_tenant(self, tenant):
        if tenant is None:
            return self.get_queryset().none()
        return self.get_queryset().filter(tenant=tenant)

    def all_objects(self):
        return UnitOfMeasureQuerySet(self.model, using=self._db)

    def dead(self):
        return self.get_queryset().dead()

    def active(self, tenant):
        return self.for_tenant(tenant).active_units()

    def by_code(self, tenant, code):
        return self.for_tenant(tenant).by_code(code).first()

    def by_type(self, tenant, uom_type):
        return self.for_tenant(tenant).by_type(uom_type)

    def base_units(self, tenant):
        return self.for_tenant(tenant).base_units()

    def default_units(self, tenant):
        return self.for_tenant(tenant).default_units()