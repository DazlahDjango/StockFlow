from django.db import models

from apps.inventory.querysets.base import InventoryQuerySet


class MovementReferenceQuerySet(InventoryQuerySet):
    def for_key(self, idempotency_key):
        if idempotency_key in (None, ""):
            return self.none()
        return self.filter(idempotency_key=idempotency_key)

    def for_keys(self, idempotency_keys):
        values = [k for k in idempotency_keys if k not in (None, "")]
        if not values:
            return self.none()
        return self.filter(idempotency_key__in=values)

    def for_type(self, reference_type):
        if reference_type is None:
            return self.none()
        return self.filter(reference_type=reference_type)

    def for_reference(self, reference_type, reference_id):
        if reference_type is None or reference_id in (None, ""):
            return self.none()
        return self.filter(reference_type=reference_type, reference_id=str(reference_id))

    def claimed(self):
        return self.filter(claimed_at__isnull=False)

    def unclaimed(self):
        return self.filter(claimed_at__isnull=True)

    def claimable(self):
        return self.unclaimed()

    def for_update(self):
        return self.select_for_update()