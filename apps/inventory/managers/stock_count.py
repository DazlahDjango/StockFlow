from apps.inventory.managers.base import InventoryManager
from apps.inventory.querysets.stock_count import StockCountQuerySet


class StockCountManager(InventoryManager.from_queryset(StockCountQuerySet)):
    use_in_migrations = True

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def open(self):
        return self.get_queryset().open()

    def submitted(self):
        return self.get_queryset().submitted()

    def reviewed(self):
        return self.get_queryset().reviewed()

    def posted(self):
        return self.get_queryset().posted()

    def cancelled(self):
        return self.get_queryset().cancelled()

    def with_lines(self):
        return self.get_queryset().with_lines()

    def with_variance(self):
        return self.get_queryset().with_variance()

    def with_non_zero_variance(self):
        return self.get_queryset().with_non_zero_variance()

    def for_update(self):
        return self.get_queryset().for_update()