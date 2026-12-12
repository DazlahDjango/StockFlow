from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import GoodsReceiptStatus, ProcurementEvent, ReceiptLineStatus
from apps.procurement.exceptions import ProcurementValidationError
from apps.procurement.models import GoodsReceiptLine, PurchaseOrderLine
from apps.procurement.services.audit import ProcurementAudit
from apps.procurement.services.integration.inventory_posting import post_receipt_to_inventory
from apps.procurement.services.reconciliation.order_status import recompute_order_receipt_status


@transaction.atomic
def post_goods_receipt(*, actor, receipt, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.receipt.post")
    ProcurementAssertions.assert_receipt_in_tenant(actor, receipt)
    ProcurementAssertions.assert_receipt_postable(receipt)

    order = receipt.purchase_order
    ProcurementAssertions.assert_order_receivable(order)

    order_lines_locked = {
        line.pk: line
        for line in PurchaseOrderLine.objects.for_order(order.pk).select_for_update()
    }

    receipt_lines = list(GoodsReceiptLine.objects.for_receipt(receipt.pk).filter(status=ReceiptLineStatus.DRAFT))
    if not receipt_lines:
        raise ProcurementValidationError("Goods receipt has no postable lines.")

    for line in receipt_lines:
        ProcurementAssertions.assert_receipt_line_belongs_to_receipt(actor, line, receipt)
        order_line = order_lines_locked.get(line.purchase_order_line_id)
        if order_line is None:
            raise ProcurementValidationError(
                "Receipt line references a missing purchase order line.",
                details={"receipt_line_id": str(line.pk)},
            )
        ProcurementAssertions.assert_order_line_belongs_to_order(actor, order_line, order)
        ProcurementAssertions.assert_receipt_line_belongs_to_order_line(actor, line, order_line)

    posted_any = False
    for line in receipt_lines:
        order_line = order_lines_locked.get(line.purchase_order_line_id)
        outstanding = order_line.quantity - order_line.received_quantity
        if Decimal(line.quantity) > Decimal(outstanding):
            raise ProcurementValidationError("Receipt line quantity exceeds outstanding order quantity.", details={"receipt_line_id": str(line.pk)})

        order_line.received_quantity = order_line.received_quantity + line.quantity
        order_line.updated_by = actor.user
        order_line.save(update_fields=["received_quantity", "updated_by", "updated_at"])

        line.status = ReceiptLineStatus.POSTED
        line.updated_by = actor.user
        line.save(update_fields=["status", "updated_by", "updated_at"])
        posted_any = True

    if not posted_any:
        raise ProcurementValidationError("Goods receipt had no lines eligible for posting.")

    partial = any((line.quantity - line.quantity) < 0 for line in receipt_lines)
    receipt.mark_posted(by=actor.user, at=timezone.now(), partial=False)

    recompute_order_receipt_status(actor=actor, order=order)

    post_receipt_to_inventory(actor=actor, tenant=receipt.tenant, receipt=receipt, lines=receipt_lines)

    ProcurementAudit.record_receipt(
        receipt=receipt,
        actor=actor,
        tenant=receipt.tenant,
        event_code=ProcurementEvent.RECEIPT_POSTED,
        metadata={"line_count": len(receipt_lines)},
    )
    return receipt