from django.db import models

from apps.inventory.constants import ACTIVE_RESERVATION_STATUSES, TERMINAL_RESERVATION_STATUSES, ReservationStatus
from apps.inventory.querysets.base import InventoryQuerySet


class StockReservationQuerySet(InventoryQuerySet):
    def for_product(self, product):
        if product is None:
            return self.none()
        product_id = getattr(product, "pk", product)
        if product_id is None:
            return self.none()
        return self.filter(product_id=product_id)

    def for_products(self, products):
        ids = [getattr(p, "pk", p) for p in products if p is not None]
        if not ids:
            return self.none()
        return self.filter(product_id__in=ids)

    def by_status(self, status):
        if status is None:
            return self.none()
        return self.filter(status=status)

    def by_statuses(self, statuses):
        values = [s for s in statuses if s is not None]
        if not values:
            return self.none()
        return self.filter(status__in=values)

    def active_reservations(self):
        return self.filter(status__in=ACTIVE_RESERVATION_STATUSES)

    def terminal(self):
        return self.filter(status__in=TERMINAL_RESERVATION_STATUSES)

    def expired(self, at=None):
        from django.utils import timezone
        moment = at or timezone.now()
        return self.active_reservations().filter(expires_at__isnull=False, expires_at__lte=moment)

    def due_for_expiry(self, at=None):
        return self.expired(at)

    def expiring_before(self, moment):
        if moment is None:
            return self.none()
        return self.active_reservations().filter(expires_at__isnull=False, expires_at__lte=moment)

    def for_reference(self, reference_type, reference_id):
        if reference_type is None or reference_id in (None, ""):
            return self.none()
        return self.filter(reference_type=reference_type, reference_id=str(reference_id))

    def for_references(self, reference_type, reference_ids):
        ids = [str(r) for r in reference_ids if r not in (None, "")]
        if reference_type is None or not ids:
            return self.none()
        return self.filter(reference_type=reference_type, reference_id__in=ids)

    def with_product(self):
        return self.select_related("product")

    def with_warehouse(self):
        return self.select_related("warehouse")

    def for_update(self):
        return self.select_for_update()