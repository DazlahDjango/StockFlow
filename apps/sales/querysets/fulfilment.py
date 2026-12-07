# apps/sales/querysets/fulfilment.py

from django.db.models import F, Q

from apps.sales.constants import FulfilmentStatus
from apps.sales.querysets.base import SalesQuerySet


class FulfilmentQuerySet(SalesQuerySet):
    def with_order(self):
        return self.select_related("order")

    def with_warehouse(self):
        return self.select_related("warehouse")

    def with_lines(self):
        return self.prefetch_related("lines")

    def with_dispatch(self):
        return self.select_related("dispatch")

    def with_full_detail(self):
        return self.with_tenant().with_order().with_warehouse().with_lines().with_dispatch().with_actor()

    def by_order(self, order):
        if order is None:
            return self.none()
        return self.filter(order=order)

    def by_order_id(self, order_id):
        if not order_id:
            return self.none()
        return self.filter(order_id=order_id)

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

    def pending(self):
        return self.filter(status=FulfilmentStatus.PENDING)

    def picking(self):
        return self.filter(status=FulfilmentStatus.PICKING)

    def picked(self):
        return self.filter(status=FulfilmentStatus.PICKED)

    def packing(self):
        return self.filter(status=FulfilmentStatus.PACKING)

    def packed(self):
        return self.filter(status=FulfilmentStatus.PACKED)

    def ready_for_dispatch(self):
        return self.filter(status=FulfilmentStatus.READY_FOR_DISPATCH)

    def dispatched(self):
        return self.filter(status=FulfilmentStatus.DISPATCHED)

    def failed(self):
        return self.filter(status=FulfilmentStatus.FAILED)

    def cancelled(self):
        return self.filter(status=FulfilmentStatus.CANCELLED)

    def active(self):
        return self.filter(status__in=[FulfilmentStatus.PENDING, FulfilmentStatus.PICKING, FulfilmentStatus.PICKED, FulfilmentStatus.PACKING, FulfilmentStatus.PACKED, FulfilmentStatus.READY_FOR_DISPATCH])

    def terminal(self):
        return self.filter(status__in=[FulfilmentStatus.DISPATCHED, FulfilmentStatus.CANCELLED, FulfilmentStatus.FAILED])

    def requiring_pick(self):
        return self.filter(status=FulfilmentStatus.PENDING)

    def requiring_pack(self):
        return self.filter(status__in=[FulfilmentStatus.PICKED, FulfilmentStatus.PICKING])

    def requiring_dispatch(self):
        return self.filter(status=FulfilmentStatus.READY_FOR_DISPATCH)

    def with_remaining_quantity(self):
        return self.filter(quantity_required__gt=F("quantity_fulfilled"))

    def search(self, term):
        if not term:
            return self
        return self.filter(Q(fulfilment_number__icontains=term) | Q(notes__icontains=term))

    def for_update(self):
        return self.select_for_update()

    def lock_for_transition(self):
        return self.select_for_update().filter(is_deleted=False)

    def ordered_by_created(self):
        return self.order_by("created_at")