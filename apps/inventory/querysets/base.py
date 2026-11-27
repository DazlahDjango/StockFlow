from django.db import models

from apps.inventory.constants import QUANTITY_DECIMAL_PLACES


class InventoryQuerySet(models.QuerySet):
    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        tenant_id = getattr(tenant, "pk", tenant)
        if tenant_id is None:
            return self.none()
        return self.filter(tenant_id=tenant_id)

    def active(self):
        return self.filter(is_deleted=False)

    def with_deleted(self):
        return self

    def only_deleted(self):
        return self.filter(is_deleted=True)

    def for_warehouse(self, warehouse):
        if warehouse is None:
            return self.none()
        warehouse_id = getattr(warehouse, "pk", warehouse)
        if warehouse_id is None:
            return self.none()
        return self.filter(warehouse_id=warehouse_id)

    def newest_first(self):
        return self.order_by("-created_at", "-id")

    def oldest_first(self):
        return self.order_by("created_at", "id")