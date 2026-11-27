from django.db import models

from apps.inventory.constants import OPEN_TRANSFER_STATUSES, TransferStatus
from apps.inventory.querysets.base import InventoryQuerySet


class StockTransferQuerySet(InventoryQuerySet):
    def by_status(self, status):
        if status is None:
            return self.none()
        return self.filter(status=status)

    def by_statuses(self, statuses):
        values = [s for s in statuses if s is not None]
        if not values:
            return self.none()
        return self.filter(status__in=values)

    def open(self):
        return self.filter(status__in=OPEN_TRANSFER_STATUSES)

    def completed(self):
        return self.filter(status=TransferStatus.COMPLETED)

    def cancelled(self):
        return self.filter(status=TransferStatus.CANCELLED)

    def for_source_warehouse(self, warehouse):
        if warehouse is None:
            return self.none()
        warehouse_id = getattr(warehouse, "pk", warehouse)
        if warehouse_id is None:
            return self.none()
        return self.filter(source_warehouse_id=warehouse_id)

    def for_destination_warehouse(self, warehouse):
        if warehouse is None:
            return self.none()
        warehouse_id = getattr(warehouse, "pk", warehouse)
        if warehouse_id is None:
            return self.none()
        return self.filter(destination_warehouse_id=warehouse_id)

    def for_warehouse(self, warehouse):
        if warehouse is None:
            return self.none()
        warehouse_id = getattr(warehouse, "pk", warehouse)
        if warehouse_id is None:
            return self.none()
        return self.filter(models.Q(source_warehouse_id=warehouse_id) | models.Q(destination_warehouse_id=warehouse_id))

    def with_lines(self):
        return self.prefetch_related("lines")

    def with_warehouses(self):
        return self.select_related("source_warehouse", "destination_warehouse")

    def for_update(self):
        return self.select_for_update()