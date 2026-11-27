from django.db import models

from apps.inventory.constants import OPEN_ADJUSTMENT_STATUSES, AdjustmentStatus
from apps.inventory.querysets.base import InventoryQuerySet


class StockAdjustmentQuerySet(InventoryQuerySet):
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
        return self.filter(status__in=OPEN_ADJUSTMENT_STATUSES)

    def pending_approval(self):
        return self.filter(status=AdjustmentStatus.PENDING_APPROVAL)

    def approved(self):
        return self.filter(status=AdjustmentStatus.APPROVED)

    def posted(self):
        return self.filter(status=AdjustmentStatus.POSTED)

    def rejected(self):
        return self.filter(status=AdjustmentStatus.REJECTED)

    def cancelled(self):
        return self.filter(status=AdjustmentStatus.CANCELLED)

    def with_lines(self):
        return self.prefetch_related("lines")

    def for_update(self):
        return self.select_for_update()