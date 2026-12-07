from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from apps.procurement.constants import PurchaseOrderStatus, PurchaseRequestStatus
from apps.procurement.models import PurchaseOrder, PurchaseRequest


@shared_task(bind=True, name="apps.procurement.tasks.cleanup.cleanup_expired_drafts")
def cleanup_expired_drafts(self, days=30):
    cutoff = timezone.now() - timedelta(days=days)
    stale_requests = PurchaseRequest.objects.active().filter(status=PurchaseRequestStatus.DRAFT, updated_at__lt=cutoff)
    stale_orders = PurchaseOrder.objects.active().filter(status=PurchaseOrderStatus.DRAFT, updated_at__lt=cutoff)
    request_count = 0
    order_count = 0
    for req in stale_requests.iterator():
        req.soft_delete()
        request_count += 1
    for order in stale_orders.iterator():
        order.soft_delete()
        order_count += 1
    return {"deleted_requests": request_count, "deleted_orders": order_count, "cutoff": cutoff.isoformat()}