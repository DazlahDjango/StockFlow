from apps.inventory.managers.base import InventoryManager
from apps.inventory.querysets.stock_reservation import StockReservationQuerySet


class StockReservationManager(InventoryManager.from_queryset(StockReservationQuerySet)):
    use_in_migrations = True

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def for_product(self, product):
        return self.get_queryset().for_product(product)

    def active_reservations(self):
        return self.get_queryset().active_reservations()

    def terminal(self):
        return self.get_queryset().terminal()

    def expired(self, at=None):
        return self.get_queryset().expired(at)

    def due_for_expiry(self, at=None):
        return self.get_queryset().due_for_expiry(at)

    def for_reference(self, reference_type, reference_id):
        return self.get_queryset().for_reference(reference_type, reference_id)

    def for_update(self):
        return self.get_queryset().for_update()