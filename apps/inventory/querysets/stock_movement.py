from django.db import models

from apps.inventory.constants import INBOUND_MOVEMENT_TYPES, MOVEMENT_TYPE_DIRECTION, NEUTRAL_MOVEMENT_TYPES, OUTBOUND_MOVEMENT_TYPES, MovementDirection, MovementType
from apps.inventory.querysets.base import InventoryQuerySet


class StockMovementQuerySet(InventoryQuerySet):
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

    def of_type(self, movement_type):
        if movement_type is None:
            return self.none()
        return self.filter(movement_type=movement_type)

    def of_types(self, movement_types):
        values = [m for m in movement_types if m is not None]
        if not values:
            return self.none()
        return self.filter(movement_type__in=values)

    def of_direction(self, direction):
        if direction is None:
            return self.none()
        return self.filter(direction=direction)

    def inbound(self):
        return self.filter(movement_type__in=INBOUND_MOVEMENT_TYPES)

    def outbound(self):
        return self.filter(movement_type__in=OUTBOUND_MOVEMENT_TYPES)

    def neutral(self):
        return self.filter(movement_type__in=NEUTRAL_MOVEMENT_TYPES)

    def for_reference(self, reference_type, reference_id):
        if reference_type is None or reference_id in (None, ""):
            return self.none()
        return self.filter(reference_type=reference_type, reference_id=str(reference_id))

    def for_references(self, reference_type, reference_ids):
        ids = [str(r) for r in reference_ids if r not in (None, "")]
        if reference_type is None or not ids:
            return self.none()
        return self.filter(reference_type=reference_type, reference_id__in=ids)

    def between(self, start, end):
        if start is not None and end is not None and start > end:
            return self.none()
        qs = self
        if start is not None:
            qs = qs.filter(occurred_at__gte=start)
        if end is not None:
            qs = qs.filter(occurred_at__lte=end)
        return qs

    def since(self, start):
        if start is None:
            return self.none()
        return self.filter(occurred_at__gte=start)

    def until(self, end):
        if end is None:
            return self.none()
        return self.filter(occurred_at__lte=end)

    def chronological(self):
        return self.order_by("occurred_at", "id")

    def reverse_chronological(self):
        return self.order_by("-occurred_at", "-id")

    def immutable(self):
        return self