from apps.procurement.managers.base import ProcurementManager
from apps.procurement.querysets.goods_receipt import GoodsReceiptQuerySet


class GoodsReceiptManager(ProcurementManager.from_queryset(GoodsReceiptQuerySet)):
    def active(self):
        return self.get_queryset().active()

    def pending_posting(self):
        return self.get_queryset().pending_posting()

    def for_order(self, order_id):
        return self.get_queryset().for_order(order_id)

    def dashboard(self):
        return self.get_queryset().dashboard()