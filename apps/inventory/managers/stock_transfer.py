from apps.inventory.managers.base import InventoryManager
from apps.inventory.querysets.stock_transfer import StockTransferQuerySet


class StockTransferManager(InventoryManager.from_queryset(StockTransferQuerySet)):
    use_in_migrations = True

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def open(self):
        return self.get_queryset().open()

    def completed(self):
        return self.get_queryset().completed()

    def cancelled(self):
        return self.get_queryset().cancelled()

    def for_warehouse(self, warehouse):
        return self.get_queryset().for_warehouse(warehouse)

    def for_source_warehouse(self, warehouse):
        return self.get_queryset().for_source_warehouse(warehouse)

    def for_destination_warehouse(self, warehouse):
        return self.get_queryset().for_destination_warehouse(warehouse)

    def with_lines(self):
        return self.get_queryset().with_lines()

    def with_warehouses(self):
        return self.get_queryset().with_warehouses()

    def for_update(self):
        return self.get_queryset().for_update()