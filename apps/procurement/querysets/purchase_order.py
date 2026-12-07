from django.db import models
from django.db.models import Count, Q, Sum, Value
from django.db.models.functions import Coalesce

from apps.procurement.constants import PurchaseOrderStatus
from apps.procurement.querysets.base import ProcurementQuerySet


class PurchaseOrderQuerySet(ProcurementQuerySet):
    def drafts(self):
        return self.filter(status=PurchaseOrderStatus.DRAFT)

    def submitted(self):
        return self.filter(status=PurchaseOrderStatus.SUBMITTED)

    def pending_approval(self):
        return self.filter(status=PurchaseOrderStatus.PENDING_APPROVAL)

    def approved(self):
        return self.filter(status=PurchaseOrderStatus.APPROVED)

    def rejected(self):
        return self.filter(status=PurchaseOrderStatus.REJECTED)

    def partially_received(self):
        return self.filter(status=PurchaseOrderStatus.PARTIALLY_RECEIVED)

    def fully_received(self):
        return self.filter(status=PurchaseOrderStatus.FULLY_RECEIVED)

    def closed(self):
        return self.filter(status=PurchaseOrderStatus.CLOSED)

    def cancelled(self):
        return self.filter(status=PurchaseOrderStatus.CANCELLED)

    def open_for_receipt(self):
        return self.filter(status__in=[PurchaseOrderStatus.APPROVED, PurchaseOrderStatus.PARTIALLY_RECEIVED])

    def pending_decision(self):
        return self.filter(status__in=[PurchaseOrderStatus.SUBMITTED, PurchaseOrderStatus.PENDING_APPROVAL])

    def for_supplier(self, supplier_id):
        if not supplier_id:
            return self.none()
        return self.filter(supplier_id=supplier_id)

    def for_warehouse(self, warehouse_id):
        if not warehouse_id:
            return self.none()
        return self.filter(destination_warehouse_id=warehouse_id)

    def for_source_request(self, request_id):
        if not request_id:
            return self.none()
        return self.filter(source_request_id=request_id)

    def by_priority(self, *priorities):
        if not priorities:
            return self
        return self.filter(priority__in=priorities)

    def search(self, term):
        qs = super().search(term)
        if not term:
            return qs
        term = str(term).strip()
        if not term:
            return qs
        return qs.filter(Q(supplier_reference__icontains=term) | Q(notes__icontains=term) | Q(tracking_number__icontains=term))

    def with_line_count(self):
        return self.annotate(line_count=Coalesce(Count("lines", distinct=True), Value(0)))

    def with_total_quantity(self):
        return self.annotate(total_quantity=Coalesce(Sum("lines__quantity"), Value(0)))

    def with_received_quantity(self):
        return self.annotate(received_quantity=Coalesce(Sum("lines__received_quantity"), Value(0)))

    def with_outstanding_quantity(self):
        return self.annotate(
            total_quantity=Coalesce(Sum("lines__quantity"), Value(0)),
            received_quantity=Coalesce(Sum("lines__received_quantity"), Value(0)),
        )

    def with_order_total(self):
        return self.annotate(order_total=Coalesce(Sum("lines__line_total"), Value(0)))

    def with_receipt_count(self):
        return self.annotate(receipt_count=Coalesce(Count("receipts", distinct=True), Value(0)))

    def with_approval_state(self):
        return self.annotate(
            pending_approval_count=Coalesce(Count("approvals", filter=Q(approvals__status="pending"), distinct=True), Value(0)),
            approved_approval_count=Coalesce(Count("approvals", filter=Q(approvals__status="approved"), distinct=True), Value(0)),
            rejected_approval_count=Coalesce(Count("approvals", filter=Q(approvals__status="rejected"), distinct=True), Value(0)),
        )

    def with_source_request(self):
        return self.select_related("source_request")

    def with_supplier(self):
        return self.select_related("supplier")

    def with_destination_warehouse(self):
        return self.select_related("destination_warehouse")

    def with_lines(self):
        return self.prefetch_related("lines")

    def with_receipts(self):
        return self.prefetch_related("receipts")

    def needs_attention(self):
        return self.filter(Q(status=PurchaseOrderStatus.PENDING_APPROVAL) | Q(status=PurchaseOrderStatus.SUBMITTED) | Q(expected_delivery_date__isnull=True, status__in=[PurchaseOrderStatus.APPROVED, PurchaseOrderStatus.PARTIALLY_RECEIVED]))

    def overdue(self, today):
        if today is None:
            return self.none()
        return self.filter(expected_delivery_date__lt=today, status__in=[PurchaseOrderStatus.APPROVED, PurchaseOrderStatus.PARTIALLY_RECEIVED])

    def due_within(self, today, cutoff):
        if today is None or cutoff is None:
            return self.none()
        return self.filter(expected_delivery_date__gte=today, expected_delivery_date__lte=cutoff, status__in=[PurchaseOrderStatus.APPROVED, PurchaseOrderStatus.PARTIALLY_RECEIVED])

    def dashboard(self):
        return self.with_line_count().with_total_quantity().with_received_quantity().with_order_total().with_receipt_count().with_approval_state()

    def for_update(self):
        return self.select_for_update()