from django.db.models import F, Q

from apps.procurement.querysets.base import ProcurementQuerySet


class PurchaseOrderLineQuerySet(ProcurementQuerySet):
    def for_order(self, order_id):
        if not order_id:
            return self.none()
        return self.filter(purchase_order_id=order_id)

    def for_product(self, product_id):
        if not product_id:
            return self.none()
        return self.filter(product_id=product_id)

    def for_sku(self, sku):
        if not sku:
            return self.none()
        return self.filter(product_sku=sku)

    def for_unit_of_measure(self, uom):
        if not uom:
            return self.none()
        return self.filter(unit_of_measure=uom)

    def ordered_by_position(self):
        return self.order_by("position", "created_at")

    def search(self, term):
        if not term:
            return self
        term = str(term).strip()
        if not term:
            return self
        return self.filter(Q(product_name__icontains=term) | Q(product_sku__icontains=term) | Q(notes__icontains=term))

    def with_order(self):
        return self.select_related("purchase_order")

    def fully_received(self):
        return self.filter(received_quantity__gte=F("quantity"))

    def partially_received(self):
        return self.filter(received_quantity__gt=0, received_quantity__lt=F("quantity"))

    def outstanding(self):
        return self.filter(received_quantity__lt=F("quantity"))

    def with_outstanding(self):
        return self.annotate(outstanding_quantity=F("quantity") - F("received_quantity"))

    def positive_quantity(self):
        return self.filter(quantity__gt=0)

    def for_update(self):
        return self.select_for_update()