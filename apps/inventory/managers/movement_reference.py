from apps.inventory.managers.base import InventoryManager
from apps.inventory.querysets.movement_reference import MovementReferenceQuerySet


class MovementReferenceManager(InventoryManager.from_queryset(MovementReferenceQuerySet)):
    use_in_migrations = True

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def for_key(self, idempotency_key):
        return self.get_queryset().for_key(idempotency_key)

    def for_type(self, reference_type):
        return self.get_queryset().for_type(reference_type)

    def for_reference(self, reference_type, reference_id):
        return self.get_queryset().for_reference(reference_type, reference_id)

    def claimed(self):
        return self.get_queryset().claimed()

    def unclaimed(self):
        return self.get_queryset().unclaimed()

    def claimable(self):
        return self.get_queryset().claimable()

    def for_update(self):
        return self.get_queryset().for_update()