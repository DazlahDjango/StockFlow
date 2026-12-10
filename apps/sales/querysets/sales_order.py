# apps/sales/querysets/sales_order.py

from django.db.models import Count, F, Q, Sum
from django.utils import timezone

from apps.sales.constants import (
    ApprovalStatus,
    SalesOrderPriority,
    SalesOrderSource,
    SalesOrderStatus,
)
from apps.sales.querysets.base import SalesQuerySet


class SalesOrderQuerySet(SalesQuerySet):
    def with_customer(self):
        return self.select_related("customer")

    def with_warehouse(self):
        return self.select_related("warehouse")

    def with_lines(self):
        return self.prefetch_related("lines")

    def with_reservations(self):
        return self.prefetch_related("reservations")

    def with_fulfilments(self):
        return self.prefetch_related("fulfilments")

    def with_dispatches(self):
        return self.prefetch_related("dispatches")

    def with_returns(self):
        return self.prefetch_related("returns")

    def with_full_detail(self):
        return self.with_tenant().with_customer().with_warehouse().with_actor().with_lines().with_reservations().with_fulfilments().with_dispatches().with_returns()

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

    def by_priority(self, priority):
        if not priority:
            return self
        if isinstance(priority, (list, tuple, set)):
            return self.filter(priority__in=priority)
        return self.filter(priority=priority)

    def by_source(self, source):
        if not source:
            return self
        return self.filter(source=source)

    def by_customer(self, customer):
        if customer is None:
            return self.none()
        return self.filter(customer=customer)

    def by_customer_id(self, customer_id):
        if not customer_id:
            return self.none()
        return self.filter(customer_id=customer_id)

    def by_warehouse(self, warehouse):
        if warehouse is None:
            return self.none()
        return self.filter(warehouse=warehouse)

    def by_warehouse_ids(self, warehouse_ids):
        if not warehouse_ids:
            return self
        return self.filter(warehouse_id__in=warehouse_ids)

    def by_number(self, number):
        if not number:
            return self.none()
        return self.filter(order_number=number)

    def by_external_reference(self, reference):
        if not reference:
            return self.none()
        return self.filter(external_reference=reference)

    def search(self, term):
        if not term:
            return self
        return self.filter(Q(order_number__icontains=term) | Q(external_reference__icontains=term) | Q(customer_name__icontains=term) | Q(notes__icontains=term))

    def draft(self):
        return self.filter(status=SalesOrderStatus.DRAFT)

    def open(self):
        return self.filter(status__in=[SalesOrderStatus.CONFIRMED, SalesOrderStatus.PARTIALLY_RESERVED, SalesOrderStatus.RESERVED, SalesOrderStatus.PARTIALLY_FULFILLED, SalesOrderStatus.PARTIALLY_DISPATCHED])

    def closed(self):
        return self.filter(status__in=[SalesOrderStatus.COMPLETED, SalesOrderStatus.CANCELLED, SalesOrderStatus.RETURNED, SalesOrderStatus.EXPIRED])

    def pending_approval(self):
        return self.filter(status=SalesOrderStatus.PENDING_APPROVAL, approval_status=ApprovalStatus.PENDING)

    def on_hold(self):
        return self.filter(status=SalesOrderStatus.ON_HOLD)

    def requiring_reservation(self):
        return self.filter(status__in=[SalesOrderStatus.CONFIRMED, SalesOrderStatus.PARTIALLY_RESERVED], reservation_policy__isnull=False)

    def requiring_fulfilment(self):
        return self.filter(status__in=[SalesOrderStatus.RESERVED, SalesOrderStatus.PARTIALLY_FULFILLED])

    def requiring_dispatch(self):
        return self.filter(status__in=[SalesOrderStatus.PARTIALLY_DISPATCHED, SalesOrderStatus.RESERVED])

    def awaiting_return(self):
        return self.filter(status__in=[SalesOrderStatus.DISPATCHED, SalesOrderStatus.COMPLETED])

    def overdue(self):
        now = timezone.now()
        return self.filter(expected_dispatch_at__isnull=False, expected_dispatch_at__lt=now).exclude(status__in=[SalesOrderStatus.COMPLETED, SalesOrderStatus.CANCELLED, SalesOrderStatus.RETURNED, SalesOrderStatus.EXPIRED])

    def due_between(self, start, end):
        filters = Q(expected_dispatch_at__isnull=False)
        if start is not None:
            filters &= Q(expected_dispatch_at__gte=start)
        if end is not None:
            filters &= Q(expected_dispatch_at__lte=end)
        return self.filter(filters)

    def expiring_before(self, moment):
        if moment is None:
            return self.none()
        return self.filter(expires_at__isnull=False, expires_at__lte=moment).exclude(status__in=[SalesOrderStatus.COMPLETED, SalesOrderStatus.CANCELLED, SalesOrderStatus.RETURNED, SalesOrderStatus.EXPIRED])

    def with_totals(self):
        return self.annotate(line_count=Count("lines", distinct=True), total_ordered_quantity=Sum("lines__quantity_ordered"), total_fulfilled_quantity=Sum("lines__quantity_fulfilled"), total_dispatched_quantity=Sum("lines__quantity_dispatched"))

    def with_line_count(self):
        return self.annotate(line_count=Count("lines", distinct=True))

    def with_remaining_quantity(self):
        return self.annotate(total_remaining_quantity=F("total_ordered_quantity") - F("total_fulfilled_quantity"))

    def high_priority(self):
        return self.filter(priority__in=[SalesOrderPriority.HIGH, SalesOrderPriority.URGENT])

    def urgent(self):
        return self.filter(priority=SalesOrderPriority.URGENT)

    def manual_source(self):
        return self.filter(source=SalesOrderSource.MANUAL)

    def api_source(self):
        return self.filter(source=SalesOrderSource.API)

    def for_update(self):
        return self.select_for_update()

    def for_update_nowait(self):
        return self.select_for_update(nowait=True)

    def for_update_skip_locked(self):
        return self.select_for_update(skip_locked=True)

    def lock_for_transition(self):
        return self.select_for_update().filter(is_deleted=False)

    def newest_first(self):
        return self.order_by("-created_at")

    def oldest_first(self):
        return self.order_by("created_at")

    def ordered_by_expected_dispatch(self):
        return self.order_by(F("expected_dispatch_at").asc(nulls_last=True))

    def ordered_by_priority(self):
            from django.db.models import Case, IntegerField, When

            priority_rank = Case(
                When(priority="urgent", then=0),
                When(priority="high", then=1),
                When(priority="normal", then=2),
                When(priority="low", then=3),
                default=4,
                output_field=IntegerField(),
            )
            return self.annotate(_priority_rank=priority_rank).order_by("_priority_rank", "-created_at")

    def reconciliation_required(self):
        return self.filter(Q(status=SalesOrderStatus.RESERVED, total_fulfilled_quantity__gt=0) | Q(status=SalesOrderStatus.DISPATCHED, total_dispatched_quantity=0))