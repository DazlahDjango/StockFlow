from django.db.models import Q

from apps.procurement.querysets.base import ProcurementQuerySet


class GoodsReceiptLineQuerySet(ProcurementQuerySet):
    def for_receipt(self, receipt_id):
        if not receipt_id:
            return self.none()
        return self.filter(goods_receipt_id=receipt_id)

    def for_order_line(self, order_line_id):
        if not order_line_id:
            return self.none()
        return self.filter(purchase_order_line_id=order_line_id)

    def for_product(self, product_id):
        if not product_id:
            return self.none()
        return self.filter(product_id=product_id)

    def ordered_by_position(self):
        return self.order_by("position", "created_at")

    def posted(self):
        return self.filter(status="posted")

    def cancelled(self):
        return self.filter(status="cancelled")

    def reversed(self):
        return self.filter(status="reversed")

    def search(self, term):
        if not term:
            return self
        term = str(term).strip()
        if not term:
            return self
        return self.filter(Q(product_name__icontains=term) | Q(product_sku__icontains=term) | Q(notes__icontains=term))

    def with_receipt(self):
        return self.select_related("goods_receipt")

    def with_order_line(self):
        return self.select_related("purchase_order_line")

    def positive_quantity(self):
        return self.filter(quantity__gt=0)

    def for_update(self):
        return self.select_for_update()