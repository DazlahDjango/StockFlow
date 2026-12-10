# apps/sales/tasks/reservation_expiry.py

from celery import shared_task

from apps.sales.constants import SALES_RESERVATION_EXPIRY_BATCH_SIZE
from apps.sales.services.reservation.reservation_expiry import ReservationExpiryService
from apps.tenants.models import Tenant


@shared_task(bind=True, name="apps.sales.tasks.reservation_expiry.expire_due_reservations", max_retries=3, default_retry_delay=60)
def expire_due_reservations(self, tenant_id=None):
    tenants = Tenant.objects.active().filter(is_deleted=False)
    if tenant_id is not None:
        tenants = tenants.filter(pk=tenant_id)
    totals = {"tenants": 0, "expired": 0}
    for tenant in tenants:
        try:
            expired = ReservationExpiryService.expire_reservations_for_tenant(
                tenant_id=tenant.pk,
                batch_size=SALES_RESERVATION_EXPIRY_BATCH_SIZE,
                actor=None,
                request=None,
            )
        except Exception as exc:
            if self.request.retries < self.max_retries:
                raise self.retry(exc=exc)
            continue
        totals["tenants"] += 1
        totals["expired"] += len(expired)
    return totals


@shared_task(bind=True, name="apps.sales.tasks.reservation_expiry.expire_reservations_for_tenant")
def expire_reservations_for_tenant(self, tenant_id):
    if not tenant_id:
        raise ValueError("tenant_id is required.")
    expired = ReservationExpiryService.expire_reservations_for_tenant(
        tenant_id=tenant_id,
        batch_size=SALES_RESERVATION_EXPIRY_BATCH_SIZE,
        actor=None,
        request=None,
    )
    return {"tenant_id": str(tenant_id), "expired": len(expired)}