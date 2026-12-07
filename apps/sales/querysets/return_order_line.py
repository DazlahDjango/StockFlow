# apps/sales/querysets/return_order_line.py

from django.db.models import F, Q

from apps.sales.constants import ReturnDisposition
from apps.sales.querysets.base import SalesQuerySet


class ReturnOrderLineQuerySet(SalesQuerySet):
    def with_return(self):
        return self.select_related("return_order")

    def with_order_line(self):
        return self.select_related("order_line")

    def with_product(self):
        return self.select_related("product")

    def with_warehouse(self):
        return self.select_related("warehouse")

    def with_full_detail(self):
        return self.with_tenant().with_return().with_order_line().with_product().with_warehouse().with_actor()

    def by_return(self, return_order):
        if return_order is None:
            return self.none()
        return self.filter(return_order=return_order)

    def by_return_id(self, return_id):
        if not return_id:
            return self.none()
        return self.filter(return_order_id=return_id)

    def by_order_line(self, order_line):
        if order_line is None:
            return self.none()
        return self.filter(order_line=order_line)

    def by_order_line_id(self, line_id):
        if not line_id:
            return self.none()
        return self.filter(order_line_id=line_id)

    def by_product(self, product):
        if product is None:
            return self.none()
        return self.filter(product=product)

    def by_product_id(self, product_id):
        if not product_id:
            return self.none()
        return self.filter(product_id=product_id)

    def by_disposition(self, disposition):
        if not disposition:
            return self
        if isinstance(disposition, (list, tuple, set)):
            return self.filter(disposition__in=disposition)
        return self.filter(disposition=disposition)

    def restock(self):
        return self.filter(disposition=ReturnDisposition.RESTOCK)

    def quarantine(self):
        return self.filter(disposition=ReturnDisposition.QUARANTINE)

    def scrap(self):
        return self.filter(disposition=ReturnDisposition.SCRAP)

    def return_to_supplier(self):
        return self.filter(disposition=ReturnDisposition.RETURN_TO_SUPPLIER)

    def repair(self):
        return self.filter(disposition=ReturnDisposition.REPAIR)

    def pending_inspection(self):
        return self.filter(disposition=ReturnDisposition.PENDING_INSPECTION)

    def requiring_disposition(self):
        return self.filter(disposition=ReturnDisposition.PENDING_INSPECTION)

    def with_remaining_quantity(self):
        return self.filter(quantity_returned__gt=F("quantity_processed"))

    def search(self, term):
        if not term:
            return self
        return self.filter(Q(sku__icontains=term) | Q(product_name__icontains=term) | Q(notes__icontains=term))

    def for_update(self):
        return self.select_for_update()

    def ordered_by_position(self):
        return self.order_by("position", "created_at")