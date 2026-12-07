from decimal import Decimal

from apps.procurement.constants import ReceiptLineStatus
from apps.procurement.exceptions import ProcurementReconciliationError
from apps.procurement.models import GoodsReceiptLine


def compute_receipt_balance(receipt):
    if receipt is None:
        raise ProcurementReconciliationError("Goods receipt is required.")
    totals = {"posted_quantity": Decimal("0"), "cancelled_quantity": Decimal("0"), "reversed_quantity": Decimal("0"), "draft_quantity": Decimal("0")}
    for line in GoodsReceiptLine.objects.for_receipt(receipt.pk):
        if line.status == ReceiptLineStatus.POSTED:
            totals["posted_quantity"] += Decimal(line.quantity or 0)
        elif line.status == ReceiptLineStatus.CANCELLED:
            totals["cancelled_quantity"] += Decimal(line.quantity or 0)
        elif line.status == ReceiptLineStatus.REVERSED:
            totals["reversed_quantity"] += Decimal(line.quantity or 0)
        else:
            totals["draft_quantity"] += Decimal(line.quantity or 0)
    return totals