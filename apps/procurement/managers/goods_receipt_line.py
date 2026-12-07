from apps.procurement.managers.base import ProcurementManager
from apps.procurement.querysets.goods_receipt_line import GoodsReceiptLineQuerySet


class GoodsReceiptLineManager(ProcurementManager.from_queryset(GoodsReceiptLineQuerySet)):
    def for_receipt(self, receipt_id):
        return self.get_queryset().for_receipt(receipt_id)

    def for_order_line(self, order_line_id):
        return self.get_queryset().for_order_line(order_line_id)

    def posted(self):
        return self.get_queryset().posted()