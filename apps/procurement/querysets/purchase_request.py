from django.db import models
from django.db.models import Count, Q, Sum, Value
from django.db.models.functions import Coalesce

from apps.procurement.constants import PurchaseRequestStatus
from apps.procurement.querysets.base import ProcurementQuerySet


class PurchaseRequestQuerySet(ProcurementQuerySet):
    def drafts(self):
        return self.filter(status=PurchaseRequestStatus.DRAFT)

    def submitted(self):
        return self.filter(status=PurchaseRequestStatus.SUBMITTED)

    def approved(self):
        return self.filter(status=PurchaseRequestStatus.APPROVED)

    def rejected(self):
        return self.filter(status=PurchaseRequestStatus.REJECTED)

    def cancelled(self):
        return self.filter(status=PurchaseRequestStatus.CANCELLED)

    def converted(self):
        return self.filter(status=PurchaseRequestStatus.CONVERTED)

    def closed(self):
        return self.filter(status=PurchaseRequestStatus.CLOSED)

    def open_for_conversion(self):
        return self.filter(status=PurchaseRequestStatus.APPROVED, converted_order__isnull=True)

    def pending_decision(self):
        return self.filter(status__in=[PurchaseRequestStatus.SUBMITTED])

    def for_requester(self, user):
        if user is None or not getattr(user, "pk", None):
            return self.none()
        return self.filter(requested_by=user)

    def for_warehouse(self, warehouse_id):
        if not warehouse_id:
            return self.none()
        return self.filter(warehouse_id=warehouse_id)

    def for_supplier(self, supplier_id):
        if not supplier_id:
            return self.none()
        return self.filter(preferred_supplier_id=supplier_id)

    def search(self, term):
        qs = super().search(term)
        if not term:
            return qs
        term = str(term).strip()
        if not term:
            return qs
        return qs.filter(Q(title__icontains=term) | Q(notes__icontains=term) | Q(reference__icontains=term))

    def with_line_count(self):
        return self.annotate(line_count=Coalesce(Count("lines", distinct=True), Value(0)))

    def with_total_quantity(self):
        return self.annotate(total_quantity=Coalesce(Sum("lines__quantity"), Value(0)))

    def with_estimated_total(self):
        return self.annotate(estimated_total=Coalesce(Sum("lines__line_total"), Value(0)))

    def with_approval_state(self):
        return self.annotate(
            pending_approval_count=Coalesce(Count("approvals", filter=Q(approvals__status="pending"), distinct=True), Value(0)),
            approved_approval_count=Coalesce(Count("approvals", filter=Q(approvals__status="approved"), distinct=True), Value(0)),
            rejected_approval_count=Coalesce(Count("approvals", filter=Q(approvals__status="rejected"), distinct=True), Value(0)),
        )

    def with_conversion_state(self):
        return self.annotate(converted_order_count=Coalesce(Count("converted_order", distinct=True), Value(0)))

    def needs_attention(self):
        return self.filter(Q(status=PurchaseRequestStatus.SUBMITTED) | Q(status=PurchaseRequestStatus.APPROVED, converted_order__isnull=True))

    def stale(self, threshold):
        if threshold is None:
            return self.none()
        return self.filter(status=PurchaseRequestStatus.SUBMITTED, updated_at__lt=threshold)

    def with_lines(self):
        return self.prefetch_related(models.Prefetch("lines", queryset=self.model.lines.rel.related_model.objects.all()))

    def dashboard(self):
        return self.with_line_count().with_total_quantity().with_estimated_total().with_approval_state()