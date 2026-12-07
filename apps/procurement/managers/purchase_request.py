from apps.procurement.managers.base import ProcurementManager
from apps.procurement.querysets.purchase_request import PurchaseRequestQuerySet


class PurchaseRequestManager(ProcurementManager.from_queryset(PurchaseRequestQuerySet)):
    def open_for_conversion(self):
        return self.get_queryset().open_for_conversion()

    def needs_attention(self):
        return self.get_queryset().needs_attention()

    def dashboard(self):
        return self.get_queryset().dashboard()