from apps.inventory.managers.base import InventoryManager
from apps.inventory.querysets.stock_balance import StockBalanceQuerySet


class StockBalanceManager(InventoryManager.from_queryset(StockBalanceQuerySet)):
    use_in_migrations = True

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def for_product(self, product):
        return self.get_queryset().for_product(product)

    def with_stock(self):
        return self.get_queryset().with_stock()

    def with_available(self):
        return self.get_queryset().with_available()

    def with_product_and_warehouse(self):
        return self.get_queryset().with_product_and_warehouse()

    def for_update(self):
        return self.get_queryset().for_update()

    def for_update_nowait(self):
        return self.get_queryset().for_update_nowait()

    def for_update_skip_locked(self):
        return self.get_queryset().for_update_skip_locked()