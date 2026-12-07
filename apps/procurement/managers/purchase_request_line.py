from apps.procurement.managers.base import ProcurementManager
from apps.procurement.querysets.purchase_request_line import PurchaseRequestLineQuerySet


class PurchaseRequestLineManager(ProcurementManager.from_queryset(PurchaseRequestLineQuerySet)):
    def for_request(self, request_id):
        return self.get_queryset().for_request(request_id)

    def positive_quantity(self):
        return self.get_queryset().positive_quantity()