from apps.procurement.managers.base import ProcurementManager
from apps.procurement.querysets.purchase_order_line import PurchaseOrderLineQuerySet


class PurchaseOrderLineManager(ProcurementManager.from_queryset(PurchaseOrderLineQuerySet)):
    def for_order(self, order_id):
        return self.get_queryset().for_order(order_id)

    def outstanding(self):
        return self.get_queryset().outstanding()

    def fully_received(self):
        return self.get_queryset().fully_received()

    def partially_received(self):
        return self.get_queryset().partially_received()