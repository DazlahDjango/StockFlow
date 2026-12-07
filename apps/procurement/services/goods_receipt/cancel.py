from django.db import transaction
from django.utils import timezone

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import GoodsReceiptStatus, ProcurementEvent, ReceiptLineStatus
from apps.procurement.exceptions import ProcurementReceiptError
from apps.procurement.models import GoodsReceiptLine
from apps.procurement.services.audit import ProcurementAudit
from apps.procurement.validators import validate_cancellation_reason


@transaction.atomic
def cancel_goods_receipt(*, actor, receipt, reason, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.receipt.cancel")
    ProcurementAssertions.assert_receipt_in_tenant(actor, receipt)
    ProcurementAssertions.assert_receipt_mutable(receipt)

    validate_cancellation_reason(reason)

    if receipt.status != GoodsReceiptStatus.DRAFT:
        raise ProcurementReceiptError("Only draft goods receipts can be cancelled.", details={"status": receipt.status})

    before = receipt

    for line in GoodsReceiptLine.objects.for_receipt(receipt.pk).filter(status=ReceiptLineStatus.DRAFT):
        line.status = ReceiptLineStatus.CANCELLED
        line.updated_by = actor.user
        line.save(update_fields=["status", "updated_by", "updated_at"])

    receipt.mark_cancelled(by=actor.user, at=timezone.now())

    ProcurementAudit.record_receipt(
        receipt=receipt,
        actor=actor,
        tenant=receipt.tenant,
        event_code=ProcurementEvent.RECEIPT_CANCELLED,
        before=before,
        metadata={"reason": reason},
    )
    return receipt