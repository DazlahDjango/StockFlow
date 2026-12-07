# apps/sales/querysets/dispatch.py

from django.db.models import Q, F

from apps.sales.constants import DispatchStatus
from apps.sales.querysets.base import SalesQuerySet


class DispatchQuerySet(SalesQuerySet):
    def with_order(self):
        return self.select_related("order")

    def with_fulfilment(self):
        return self.select_related("fulfilment")

    def with_customer(self):
        return self.select_related("customer")

    def with_lines(self):
        return self.prefetch_related("lines")

    def with_full_detail(self):
        return self.with_tenant().with_order().with_fulfilment().with_customer().with_lines().with_actor()

    def by_order(self, order):
        if order is None:
            return self.none()
        return self.filter(order=order)

    def by_order_id(self, order_id):
        if not order_id:
            return self.none()
        return self.filter(order_id=order_id)

    def by_fulfilment(self, fulfilment):
        if fulfilment is None:
            return self.none()
        return self.filter(fulfilment=fulfilment)

    def by_customer(self, customer):
        if customer is None:
            return self.none()
        return self.filter(customer=customer)

    def by_number(self, number):
        if not number:
            return self.none()
        return self.filter(dispatch_number=number)

    def by_tracking_number(self, tracking):
        if not tracking:
            return self.none()
        return self.filter(tracking_number=tracking)

    def by_carrier(self, carrier):
        if not carrier:
            return self.none()
        return self.filter(carrier=carrier)

    def by_status(self, status):
        if not status:
            return self
        if isinstance(status, (list, tuple, set)):
            return self.filter(status__in=status)
        return self.filter(status=status)

    def draft(self):
        return self.filter(status=DispatchStatus.DRAFT)

    def ready(self):
        return self.filter(status=DispatchStatus.READY)

    def in_transit(self):
        return self.filter(status=DispatchStatus.IN_TRANSIT)

    def delivered(self):
        return self.filter(status=DispatchStatus.DELIVERED)

    def failed(self):
        return self.filter(status=DispatchStatus.FAILED)

    def returned(self):
        return self.filter(status=DispatchStatus.RETURNED)

    def cancelled(self):
        return self.filter(status=DispatchStatus.CANCELLED)

    def active(self):
        return self.filter(status__in=[DispatchStatus.DRAFT, DispatchStatus.READY, DispatchStatus.IN_TRANSIT])

    def terminal(self):
        return self.filter(status__in=[DispatchStatus.DELIVERED, DispatchStatus.FAILED, DispatchStatus.RETURNED, DispatchStatus.CANCELLED])

    def awaiting_delivery_confirmation(self):
        return self.filter(status=DispatchStatus.IN_TRANSIT)

    def overdue_delivery(self, moment):
        if moment is None:
            return self.none()
        return self.filter(status=DispatchStatus.IN_TRANSIT, expected_delivery_at__isnull=False, expected_delivery_at__lt=moment)

    def search(self, term):
        if not term:
            return self
        return self.filter(Q(dispatch_number__icontains=term) | Q(tracking_number__icontains=term) | Q(carrier__icontains=term) | Q(notes__icontains=term))

    def for_update(self):
        return self.select_for_update()

    def lock_for_transition(self):
        return self.select_for_update().filter(is_deleted=False)

    def ordered_by_dispatched(self):
        return self.order_by(F("dispatched_at").asc(nulls_last=True))