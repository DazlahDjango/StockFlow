from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from apps.common.models import AuditEvent
from apps.warehouse.services.audit.warehouse_audit import WAREHOUSE_AUDIT_TARGET_PREFIX


DEFAULT_RETENTION_DAYS = 365


@shared_task(name="warehouse.audit.purge_expired")
def purge_expired_warehouse_audit(retention_days=DEFAULT_RETENTION_DAYS):
    cutoff = timezone.now() - timedelta(days=retention_days)
    qs = AuditEvent.objects.filter(target_type__startswith=f"{WAREHOUSE_AUDIT_TARGET_PREFIX}.", created_at__lt=cutoff)
    count = qs.count()
    qs.delete()
    return {"purged": count, "cutoff": cutoff.isoformat()}