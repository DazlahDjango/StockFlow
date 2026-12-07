from django.db import models
from django.db.models import Count, Q, Sum, Value
from django.db.models.functions import Coalesce

from apps.procurement.constants import GoodsReceiptStatus
from apps.procurement.querysets.base import ProcurementQuerySet


class GoodsReceiptQuerySet(ProcurementQuerySet):
    def drafts(self):
        return self.filter(status=GoodsReceiptStatus.DRAFT)

    def posted(self):
        return self.filter(status=GoodsReceiptStatus.POSTED)

    def partially_posted(self):
        return self.filter(status=GoodsReceiptStatus.PARTIALLY_POSTED)

    def cancelled(self):
        return self.filter(status=GoodsReceiptStatus.CANCELLED)

    def reversed(self):
        return self.filter(status=GoodsReceiptStatus.REVERSED)

    def active(self):
        return self.filter(status__in=[GoodsReceiptStatus.DRAFT, GoodsReceiptStatus.PARTIALLY_POSTED, GoodsReceiptStatus.POSTED])

    def for_order(self, order_id):
        if not order_id:
            return self.none()
        return self.filter(purchase_order_id=order_id)

    def for_warehouse(self, warehouse_id):
        if not warehouse_id:
            return self.none()
        return self.filter(warehouse_id=warehouse_id)

    def for_supplier(self, supplier_id):
        if not supplier_id:
            return self.none()
        return self.filter(supplier_id=supplier_id)

    def by_tracking_number(self, tracking_number):
        if not tracking_number:
            return self.none()
        return self.filter(tracking_number=tracking_number)

    def search(self, term):
        qs = super().search(term)
        if not term:
            return qs
        term = str(term).strip()
        if not term:
            return qs
        return qs.filter(Q(tracking_number__icontains=term) | Q(notes__icontains=term) | Q(supplier_reference__icontains=term))

    def with_line_count(self):
        return self.annotate(line_count=Coalesce(Count("lines", distinct=True), Value(0)))

    def with_total_quantity(self):
        return self.annotate(total_quantity=Coalesce(Sum("lines__quantity"), Value(0)))

    def with_order(self):
        return self.select_related("purchase_order")

    def with_supplier(self):
        return self.select_related("supplier")

    def with_warehouse(self):
        return self.select_related("warehouse")

    def with_lines(self):
        return self.prefetch_related("lines")

    def pending_posting(self):
        return self.filter(status=GoodsReceiptStatus.DRAFT)

    def dashboard(self):
        return self.with_line_count().with_total_quantity()

    def for_update(self):
        return self.select_for_update()