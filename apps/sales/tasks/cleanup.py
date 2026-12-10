# apps/sales/tasks/cleanup.py

from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from apps.common.models import AuditEvent


@shared_task(bind=True, name="apps.sales.tasks.cleanup.purge_expired_audit", max_retries=2, default_retry_delay=300)
def purge_expired_audit(self, retention_days=365, batch_size=5000):
    cutoff = timezone.now() - timedelta(days=retention_days)
    event_ids = list(
        AuditEvent.objects.filter(
            target_type__startswith="sales.",
            created_at__lt=cutoff,
        )
        .order_by("created_at")
        .values_list("pk", flat=True)[:batch_size]
    )
    deleted, _ = AuditEvent.objects.filter(pk__in=event_ids).delete()
    return {"deleted": deleted, "cutoff": cutoff.isoformat()}


@shared_task(bind=True, name="apps.sales.tasks.cleanup.purge_soft_deleted", max_retries=2, default_retry_delay=300)
def purge_soft_deleted(self, retention_days=180, batch_size=1000):
    cutoff = timezone.now() - timedelta(days=retention_days)
    from apps.sales.models import (
        Cancellation,
        Customer,
        CustomerContact,
        Reservation,
        SalesNote,
        SalesOrderLine,
    )

    purged = {}
    for model in (SalesOrderLine, Reservation, CustomerContact, SalesNote, Cancellation, Customer):
        qs = model.all_objects.filter(is_deleted=True, deleted_at__lt=cutoff)[:batch_size]
        count = 0
        for obj in qs:
            try:
                obj.delete()
                count += 1
            except Exception:
                continue
        purged[model.__name__] = count
    return purged


@shared_task(bind=True, name="apps.sales.tasks.cleanup.purge_expired_idempotency", max_retries=2, default_retry_delay=300)
def purge_expired_idempotency(self, older_than_days=7, batch_size=500):
    cutoff = timezone.now() - timedelta(days=older_than_days)
    from apps.sales.models import SalesOrder
    qs = SalesOrder.all_objects.filter(idempotency_key__gt="", created_at__lt=cutoff)[:batch_size]
    cleared = 0
    for order in qs:
        order.idempotency_key = ""
        order.save(update_fields=["idempotency_key", "updated_at"])
        cleared += 1
    return {"cleared": cleared, "cutoff": cutoff.isoformat()}