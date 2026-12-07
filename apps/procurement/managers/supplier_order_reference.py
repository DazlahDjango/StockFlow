from apps.procurement.managers.base import ProcurementManager
from apps.procurement.querysets.supplier_order_reference import SupplierOrderReferenceQuerySet


class SupplierOrderReferenceManager(ProcurementManager.from_queryset(SupplierOrderReferenceQuerySet)):
    def active(self):
        return self.get_queryset().active()

    def for_order(self, order_id):
        return self.get_queryset().for_order(order_id)

    def for_supplier(self, supplier_id):
        return self.get_queryset().for_supplier(supplier_id)