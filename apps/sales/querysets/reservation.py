# apps/sales/querysets/reservation.py

from django.db.models import Q
from django.utils import timezone

from apps.sales.constants import ReservationStatus
from apps.sales.querysets.base import SalesQuerySet


class ReservationQuerySet(SalesQuerySet):
    def with_order(self):
        return self.select_related("order")

    def with_line(self):
        return self.select_related("line")

    def with_product(self):
        return self.select_related("product")

    def with_warehouse(self):
        return self.select_related("warehouse")

    def with_full_detail(self):
        return self.with_tenant().with_order().with_line().with_product().with_warehouse().with_actor()

    def by_order(self, order):
        if order is None:
            return self.none()
        return self.filter(order=order)

    def by_order_id(self, order_id):
        if not order_id:
            return self.none()
        return self.filter(order_id=order_id)

    def by_line(self, line):
        if line is None:
            return self.none()
        return self.filter(line=line)

    def by_line_id(self, line_id):
        if not line_id:
            return self.none()
        return self.filter(line_id=line_id)

    def by_product(self, product):
        if product is None:
            return self.none()
        return self.filter(product=product)

    def by_product_id(self, product_id):
        if not product_id:
            return self.none()
        return self.filter(product_id=product_id)

    def by_warehouse(self, warehouse):
        if warehouse is None:
            return self.none()
        return self.filter(warehouse=warehouse)

    def by_status(self, status):
        if not status:
            return self
        if isinstance(status, (list, tuple, set)):
            return self.filter(status__in=status)
        return self.filter(status=status)

    def active(self):
        return self.filter(status__in=[ReservationStatus.ACTIVE, ReservationStatus.PARTIALLY_CONSUMED])

    def released(self):
        return self.filter(status=ReservationStatus.RELEASED)

    def expired(self):
        return self.filter(status=ReservationStatus.EXPIRED)

    def consumed(self):
        return self.filter(status=ReservationStatus.CONSUMED)

    def cancelled(self):
        return self.filter(status=ReservationStatus.CANCELLED)

    def terminal(self):
        return self.filter(status__in=[ReservationStatus.CONSUMED, ReservationStatus.RELEASED, ReservationStatus.EXPIRED, ReservationStatus.CANCELLED])

    def expiring_before(self, moment):
        if moment is None:
            return self.none()
        return self.filter(status__in=[ReservationStatus.ACTIVE, ReservationStatus.PARTIALLY_CONSUMED], expires_at__isnull=False, expires_at__lte=moment)

    def expired_by_ttl(self):
        now = timezone.now()
        return self.filter(status__in=[ReservationStatus.ACTIVE, ReservationStatus.PARTIALLY_CONSUMED], expires_at__isnull=False, expires_at__lt=now)

    def with_remaining_quantity(self):
        return self.filter(quantity_reserved__gt=0)

    def search(self, term):
        if not term:
            return self
        return self.filter(Q(reference__icontains=term) | Q(notes__icontains=term))

    def for_update(self):
        return self.select_for_update()

    def lock_for_transition(self):
        return self.select_for_update().filter(is_deleted=False)

    def ordered_by_expiry(self):
        return self.order_by("expires_at")