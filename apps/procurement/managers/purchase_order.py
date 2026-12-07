from apps.procurement.managers.base import ProcurementManager
from apps.procurement.querysets.purchase_order import PurchaseOrderQuerySet


class PurchaseOrderManager(ProcurementManager.from_queryset(PurchaseOrderQuerySet)):
    def open_for_receipt(self):
        return self.get_queryset().open_for_receipt()

    def pending_decision(self):
        return self.get_queryset().pending_decision()

    def needs_attention(self):
        return self.get_queryset().needs_attention()

    def dashboard(self):
        return self.get_queryset().dashboard()

    def overdue(self, today):
        return self.get_queryset().overdue(today)

    def due_within(self, today, cutoff):
        return self.get_queryset().due_within(today, cutoff)