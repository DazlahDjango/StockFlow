# apps/sales/querysets/return_order.py

from django.db.models import Count, Q, Sum
from django.utils import timezone

from apps.sales.constants import ReturnStatus
from apps.sales.querysets.base import SalesQuerySet


class ReturnOrderQuerySet(SalesQuerySet):
    def with_order(self):
        return self.select_related("order")

    def with_customer(self):
        return self.select_related("customer")

    def with_warehouse(self):
        return self.select_related("warehouse")

    def with_dispatch(self):
        return self.select_related("dispatch")

    def with_lines(self):
        return self.prefetch_related("lines")

    def with_full_detail(self):
        return self.with_tenant().with_order().with_customer().with_warehouse().with_dispatch().with_lines().with_actor()

    def by_order(self, order):
        if order is None:
            return self.none()
        return self.filter(order=order)

    def by_order_id(self, order_id):
        if not order_id:
            return self.none()
        return self.filter(order_id=order_id)

    def by_customer(self, customer):
        if customer is None:
            return self.none()
        return self.filter(customer=customer)

    def by_warehouse(self, warehouse):
        if warehouse is None:
            return self.none()
        return self.filter(warehouse=warehouse)

    def by_dispatch(self, dispatch):
        if dispatch is None:
            return self.none()
        return self.filter(dispatch=dispatch)

    def by_number(self, number):
        if not number:
            return self.none()
        return self.filter(return_number=number)

    def by_status(self, status):
        if not status:
            return self
        if isinstance(status, (list, tuple, set)):
            return self.filter(status__in=status)
        return self.filter(status=status)

    def by_reason(self, reason):
        if not reason:
            return self
        return self.filter(reason=reason)

    def requested(self):
        return self.filter(status=ReturnStatus.REQUESTED)

    def pending_approval(self):
        return self.filter(status=ReturnStatus.PENDING_APPROVAL)

    def approved(self):
        return self.filter(status=ReturnStatus.APPROVED)

    def rejected(self):
        return self.filter(status=ReturnStatus.REJECTED)

    def receiving(self):
        return self.filter(status=ReturnStatus.RECEIVING)

    def received(self):
        return self.filter(status=ReturnStatus.RECEIVED)

    def inspecting(self):
        return self.filter(status=ReturnStatus.INSPECTING)

    def restocked(self):
        return self.filter(status=ReturnStatus.RESTOCKED)

    def written_off(self):
        return self.filter(status=ReturnStatus.WRITTEN_OFF)

    def completed(self):
        return self.filter(status=ReturnStatus.COMPLETED)

    def cancelled(self):
        return self.filter(status=ReturnStatus.CANCELLED)

    def open(self):
        return self.filter(status__in=[ReturnStatus.REQUESTED, ReturnStatus.PENDING_APPROVAL, ReturnStatus.APPROVED, ReturnStatus.RECEIVING, ReturnStatus.INSPECTING])

    def terminal(self):
        return self.filter(status__in=[ReturnStatus.COMPLETED, ReturnStatus.CANCELLED, ReturnStatus.REJECTED, ReturnStatus.RESTOCKED, ReturnStatus.WRITTEN_OFF])

    def requiring_approval(self):
        return self.filter(status__in=[ReturnStatus.REQUESTED, ReturnStatus.PENDING_APPROVAL])

    def requiring_receipt(self):
        return self.filter(status=ReturnStatus.APPROVED)

    def requiring_inspection(self):
        return self.filter(status=ReturnStatus.RECEIVED)

    def awaiting_disposition(self):
        return self.filter(status=ReturnStatus.INSPECTING)

    def overdue(self, window_days):
        if not window_days:
            return self.none()
        cutoff = timezone.now() - timezone.timedelta(days=int(window_days))
        return self.filter(status__in=[ReturnStatus.REQUESTED, ReturnStatus.PENDING_APPROVAL], created_at__lt=cutoff)

    def search(self, term):
        if not term:
            return self
        return self.filter(Q(return_number__icontains=term) | Q(reason_details__icontains=term) | Q(notes__icontains=term))

    def with_totals(self):
        return self.annotate(line_count=Count("lines", distinct=True), total_quantity_returned=Sum("lines__quantity_returned"))

    def with_line_count(self):
        return self.annotate(line_count=Count("lines", distinct=True))

    def for_update(self):
        return self.select_for_update()

    def lock_for_transition(self):
        return self.select_for_update().filter(is_deleted=False)

    def newest_first(self):
        return self.order_by("-created_at")