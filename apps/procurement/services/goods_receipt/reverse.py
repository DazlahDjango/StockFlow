from django.db import transaction
from django.utils import timezone

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ProcurementEvent, ReceiptLineStatus
from apps.procurement.exceptions import ProcurementReceiptError
from apps.procurement.models import GoodsReceiptLine, PurchaseOrderLine
from apps.procurement.services.audit import ProcurementAudit
from apps.procurement.services.integration.inventory_posting import reverse_receipt_in_inventory
from apps.procurement.services.reconciliation.order_status import recompute_order_receipt_status
from apps.procurement.validators import validate_reversal_reason


@transaction.atomic
def reverse_goods_receipt(*, actor, receipt, reason, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.receipt.reverse")
    ProcurementAssertions.assert_receipt_in_tenant(actor, receipt)
    ProcurementAssertions.assert_receipt_reversible(receipt)

    validate_reversal_reason(reason)

    order = receipt.purchase_order
    order_lines_locked = {
        line.pk: line
        for line in PurchaseOrderLine.objects.for_order(order.pk).select_for_update()
    }

    posted_lines = list(GoodsReceiptLine.objects.for_receipt(receipt.pk).filter(status=ReceiptLineStatus.POSTED))
    if not posted_lines:
        raise ProcurementReceiptError("Goods receipt has no posted lines to reverse.")

    before = receipt

    for line in posted_lines:
        order_line = order_lines_locked.get(line.purchase_order_line_id)
        if order_line is None:
            raise ProcurementReceiptError("Receipt line references a missing purchase order line.", details={"receipt_line_id": str(line.pk)})
        new_received = order_line.received_quantity - line.quantity
        if new_received < 0:
            raise ProcurementReceiptError("Reversal would drive received quantity below zero.", details={"receipt_line_id": str(line.pk)})
        order_line.received_quantity = new_received
        order_line.updated_by = actor.user
        order_line.save(update_fields=["received_quantity", "updated_by", "updated_at"])

        line.status = ReceiptLineStatus.REVERSED
        line.updated_by = actor.user
        line.save(update_fields=["status", "updated_by", "updated_at"])

    receipt.mark_reversed(by=actor.user, at=timezone.now())

    recompute_order_receipt_status(actor=actor, order=order)

    reverse_receipt_in_inventory(actor=actor, tenant=receipt.tenant, receipt=receipt, lines=posted_lines)

    ProcurementAudit.record_receipt(
        receipt=receipt,
        actor=actor,
        tenant=receipt.tenant,
        event_code=ProcurementEvent.RECEIPT_REVERSED,
        before=before,
        metadata={"reason": reason, "line_count": len(posted_lines)},
    )
    return receipt