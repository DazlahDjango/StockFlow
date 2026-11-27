from django.db import models

from apps.inventory.querysets.base import InventoryQuerySet


class InventoryManager(models.Manager.from_queryset(InventoryQuerySet)):
    use_in_migrations = True

    def get_queryset(self):
        return super().get_queryset()

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def active(self):
        return self.get_queryset().active()

    def with_deleted(self):
        return self.get_queryset().with_deleted()

    def only_deleted(self):
        return self.get_queryset().only_deleted()