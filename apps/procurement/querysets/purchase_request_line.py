from django.db.models import Q

from apps.procurement.querysets.base import ProcurementQuerySet


class PurchaseRequestLineQuerySet(ProcurementQuerySet):
    def for_request(self, request_id):
        if not request_id:
            return self.none()
        return self.filter(purchase_request_id=request_id)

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

    def with_request(self):
        return self.select_related("purchase_request")

    def with_totals(self):
        return self.select_related("purchase_request")

    def excluding_cancelled_requests(self):
        return self.exclude(purchase_request__status="cancelled")

    def positive_quantity(self):
        return self.filter(quantity__gt=0)