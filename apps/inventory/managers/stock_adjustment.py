from apps.inventory.managers.base import InventoryManager
from apps.inventory.querysets.stock_adjustment import StockAdjustmentQuerySet


class StockAdjustmentManager(InventoryManager.from_queryset(StockAdjustmentQuerySet)):
    use_in_migrations = True

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def open(self):
        return self.get_queryset().open()

    def pending_approval(self):
        return self.get_queryset().pending_approval()

    def approved(self):
        return self.get_queryset().approved()

    def posted(self):
        return self.get_queryset().posted()

    def rejected(self):
        return self.get_queryset().rejected()

    def cancelled(self):
        return self.get_queryset().cancelled()

    def with_lines(self):
        return self.get_queryset().with_lines()

    def for_update(self):
        return self.get_queryset().for_update()