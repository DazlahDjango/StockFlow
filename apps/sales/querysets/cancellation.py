# apps/sales/querysets/cancellation.py

from django.db.models import Q

from apps.sales.constants import CancellationStatus
from apps.sales.querysets.base import SalesQuerySet


class CancellationQuerySet(SalesQuerySet):
    def with_order(self):
        return self.select_related("order")

    def with_requested_by(self):
        return self.select_related("requested_by")

    def with_approved_by(self):
        return self.select_related("approved_by")

    def with_full_detail(self):
        return self.with_tenant().with_order().with_requested_by().with_approved_by().with_actor()

    def by_order(self, order):
        if order is None:
            return self.none()
        return self.filter(order=order)

    def by_order_id(self, order_id):
        if not order_id:
            return self.none()
        return self.filter(order_id=order_id)

    def by_status(self, status):
        if not status:
            return self
        if isinstance(status, (list, tuple, set)):
            return self.filter(status__in=status)
        return self.filter(status=status)

    def requested(self):
        return self.filter(status=CancellationStatus.REQUESTED)

    def approved(self):
        return self.filter(status=CancellationStatus.APPROVED)

    def rejected(self):
        return self.filter(status=CancellationStatus.REJECTED)

    def completed(self):
        return self.filter(status=CancellationStatus.COMPLETED)

    def pending(self):
        return self.filter(status=CancellationStatus.REQUESTED)

    def resolved(self):
        return self.filter(status__in=[CancellationStatus.APPROVED, CancellationStatus.REJECTED, CancellationStatus.COMPLETED])

    def by_reason(self, reason):
        if not reason:
            return self
        return self.filter(reason=reason)

    def search(self, term):
        if not term:
            return self
        return self.filter(Q(reference__icontains=term) | Q(notes__icontains=term) | Q(reason_details__icontains=term))

    def for_update(self):
        return self.select_for_update()

    def lock_for_transition(self):
        return self.select_for_update().filter(is_deleted=False)

    def newest_first(self):
        return self.order_by("-created_at")