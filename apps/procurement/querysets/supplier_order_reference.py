from django.db.models import Q

from apps.procurement.constants import SupplierOrderReferenceStatus
from apps.procurement.querysets.base import ProcurementQuerySet


class SupplierOrderReferenceQuerySet(ProcurementQuerySet):
    def active(self):
        return self.filter(status=SupplierOrderReferenceStatus.ACTIVE)

    def fulfilled(self):
        return self.filter(status=SupplierOrderReferenceStatus.FULFILLED)

    def cancelled(self):
        return self.filter(status=SupplierOrderReferenceStatus.CANCELLED)

    def for_order(self, order_id):
        if not order_id:
            return self.none()
        return self.filter(purchase_order_id=order_id)

    def for_supplier(self, supplier_id):
        if not supplier_id:
            return self.none()
        return self.filter(supplier_id=supplier_id)

    def by_reference(self, reference):
        if not reference:
            return self.none()
        return self.filter(reference=reference)

    def search(self, term):
        if not term:
            return self
        term = str(term).strip()
        if not term:
            return self
        return self.filter(Q(reference__icontains=term) | Q(notes__icontains=term))

    def with_order(self):
        return self.select_related("purchase_order")

    def with_supplier(self):
        return self.select_related("supplier")