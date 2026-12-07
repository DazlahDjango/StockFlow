# apps/sales/querysets/sales_order_line.py

from django.db.models import F, Q

from apps.sales.constants import SalesOrderLineStatus
from apps.sales.querysets.base import SalesQuerySet


class SalesOrderLineQuerySet(SalesQuerySet):
    def with_order(self):
        return self.select_related("order")

    def with_product(self):
        return self.select_related("product")

    def with_warehouse(self):
        return self.select_related("warehouse")

    def with_reservations(self):
        return self.prefetch_related("reservations")

    def with_fulfilments(self):
        return self.prefetch_related("fulfilments")

    def with_returns(self):
        return self.prefetch_related("return_lines")

    def with_full_detail(self):
        return self.with_tenant().with_order().with_product().with_warehouse().with_reservations().with_fulfilments().with_returns().with_actor()

    def by_order(self, order):
        if order is None:
            return self.none()
        return self.filter(order=order)

    def by_order_id(self, order_id):
        if not order_id:
            return self.none()
        return self.filter(order_id=order_id)

    def by_order_number(self, number):
        if not number:
            return self.none()
        return self.filter(order__order_number=number)

    def by_product(self, product):
        if product is None:
            return self.none()
        return self.filter(product=product)

    def by_product_ids(self, product_ids):
        if not product_ids:
            return self
        return self.filter(product_id__in=product_ids)

    def by_sku(self, sku):
        if not sku:
            return self.none()
        return self.filter(sku=sku)

    def by_status(self, status):
        if not status:
            return self
        if isinstance(status, (list, tuple, set)):
            return self.filter(status__in=status)
        return self.filter(status=status)

    def by_statuses(self, statuses):
        if not statuses:
            return self
        return self.filter(status__in=statuses)

    def pending(self):
        return self.filter(status=SalesOrderLineStatus.PENDING)

    def reserved(self):
        return self.filter(status__in=[SalesOrderLineStatus.RESERVED, SalesOrderLineStatus.PARTIALLY_RESERVED])

    def picked(self):
        return self.filter(status=SalesOrderLineStatus.PICKED)

    def packed(self):
        return self.filter(status=SalesOrderLineStatus.PACKED)

    def dispatched(self):
        return self.filter(status=SalesOrderLineStatus.DISPATCHED)

    def backordered(self):
        return self.filter(status=SalesOrderLineStatus.BACKORDERED)

    def cancelled(self):
        return self.filter(status=SalesOrderLineStatus.CANCELLED)

    def returned(self):
        return self.filter(status=SalesOrderLineStatus.RETURNED)

    def requiring_reservation(self):
        return self.filter(status=SalesOrderLineStatus.PENDING)

    def requiring_fulfilment(self):
        return self.filter(status__in=[SalesOrderLineStatus.RESERVED, SalesOrderLineStatus.PARTIALLY_RESERVED])

    def requiring_dispatch(self):
        return self.filter(status__in=[SalesOrderLineStatus.PICKED, SalesOrderLineStatus.PACKED])

    def with_remaining_quantity(self):
        return self.filter(quantity_ordered__gt=F("quantity_fulfilled"))

    def with_remaining_dispatch_quantity(self):
        return self.filter(quantity_fulfilled__gt=F("quantity_dispatched"))

    def with_remaining_return_quantity(self):
        return self.filter(quantity_dispatched__gt=F("quantity_returned"))

    def zero_quantity(self):
        return self.filter(quantity_ordered__lte=0)

    def search(self, term):
        if not term:
            return self
        return self.filter(Q(sku__icontains=term) | Q(product_name__icontains=term) | Q(notes__icontains=term))

    def for_update(self):
        return self.select_for_update()

    def lock_for_transition(self):
        return self.select_for_update().filter(is_deleted=False)

    def ordered_by_position(self):
        return self.order_by("position", "created_at")

    def with_totals(self):
        return self.annotate(line_subtotal_calculated=F("quantity_ordered") * F("unit_price"))