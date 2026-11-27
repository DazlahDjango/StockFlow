from apps.inventory.managers.base import InventoryManager
from apps.inventory.querysets.stock_movement import StockMovementQuerySet


class StockMovementManager(InventoryManager.from_queryset(StockMovementQuerySet)):
    use_in_migrations = True

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def for_product(self, product):
        return self.get_queryset().for_product(product)

    def inbound(self):
        return self.get_queryset().inbound()

    def outbound(self):
        return self.get_queryset().outbound()

    def neutral(self):
        return self.get_queryset().neutral()

    def for_reference(self, reference_type, reference_id):
        return self.get_queryset().for_reference(reference_type, reference_id)

    def chronological(self):
        return self.get_queryset().chronological()

    def reverse_chronological(self):
        return self.get_queryset().reverse_chronological()