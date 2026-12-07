from celery import shared_task
from django.utils import timezone

from apps.procurement.constants import GoodsReceiptStatus
from apps.procurement.models import GoodsReceipt
from apps.procurement.services.reconciliation.receipt_balance import compute_receipt_balance


@shared_task(bind=True, name="apps.procurement.tasks.receipt_reconciliation.reconcile_receipts")
def reconcile_receipts(self, tenant_id=None):
    qs = GoodsReceipt.objects.active().filter(status__in=[GoodsReceiptStatus.POSTED, GoodsReceiptStatus.PARTIALLY_POSTED])
    if tenant_id is not None:
        qs = qs.filter(tenant_id=tenant_id)
    reconciled = 0
    for receipt in qs.iterator():
        compute_receipt_balance(receipt)
        reconciled += 1
    return {"reconciled": reconciled, "generated_at": timezone.now().isoformat()}