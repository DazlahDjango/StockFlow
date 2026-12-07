from celery import shared_task
from django.utils import timezone

from apps.procurement.constants import PurchaseOrderStatus
from apps.procurement.exceptions import ProcurementReconciliationError
from apps.procurement.models import PurchaseOrder
from apps.procurement.services.reconciliation.order_status import recompute_order_receipt_status


@shared_task(bind=True, name="apps.procurement.tasks.outstanding_recalc.recalculate_outstanding_orders")
def recalculate_outstanding_orders(self, tenant_id=None):
    qs = PurchaseOrder.objects.active().filter(status__in=[PurchaseOrderStatus.APPROVED, PurchaseOrderStatus.PARTIALLY_RECEIVED])
    if tenant_id is not None:
        qs = qs.filter(tenant_id=tenant_id)
    processed = 0
    errors = 0
    for order in qs.iterator():
        try:
            recompute_order_receipt_status(actor=None, order=order)
            processed += 1
        except ProcurementReconciliationError:
            errors += 1
    return {"processed": processed, "errors": errors, "finished_at": timezone.now().isoformat()}