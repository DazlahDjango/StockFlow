from django.db import models

from apps.inventory.constants import OPEN_COUNT_STATUSES, CountStatus
from apps.inventory.querysets.base import InventoryQuerySet


class StockCountQuerySet(InventoryQuerySet):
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
        return self.filter(status__in=OPEN_COUNT_STATUSES)

    def submitted(self):
        return self.filter(status=CountStatus.SUBMITTED)

    def reviewed(self):
        return self.filter(status=CountStatus.REVIEWED)

    def posted(self):
        return self.filter(status=CountStatus.POSTED)

    def cancelled(self):
        return self.filter(status=CountStatus.CANCELLED)

    def with_lines(self):
        return self.prefetch_related("lines")

    def with_variance(self):
        return self.annotate(total_variance=models.Sum("lines__variance"))

    def with_non_zero_variance(self):
        return self.with_variance().exclude(total_variance=0)

    def for_update(self):
        return self.select_for_update()