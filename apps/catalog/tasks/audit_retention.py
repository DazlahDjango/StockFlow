# apps/catalog/tasks/audit_retention.py

import logging

from celery import shared_task
from django.utils import timezone

from apps.common.constants import AuditAction
from apps.common.models import AuditEvent

logger = logging.getLogger(__name__)

__all__ = ["purge_catalog_audit_events"]

_CATALOG_ACTIONS = (AuditAction.CREATE, AuditAction.UPDATE, AuditAction.SOFT_DELETE, AuditAction.RESTORE, AuditAction.EXPORT, AuditAction.IMPORT, AuditAction.POST)


@shared_task(bind=True, name="apps.catalog.tasks.audit_retention.purge_catalog_audit_events", max_retries=3, default_retry_delay=120)
def purge_catalog_audit_events(self, *, tenant_id=None, retention_days=365, batch_size=1000):
    try:
        cutoff = timezone.now() - timezone.timedelta(days=retention_days)
        qs = AuditEvent.objects.filter(target_type__startswith="catalog.", created_at__lt=cutoff, action__in=_CATALOG_ACTIONS)
        if tenant_id is not None:
            qs = qs.filter(tenant_id=tenant_id)
        total = 0
        while True:
            ids = list(qs.values_list("id", flat=True)[:batch_size])
            if not ids:
                break
            deleted, _ = AuditEvent.objects.filter(id__in=ids).delete()
            total += deleted
        logger.info("catalog.purge_audit_events completed", extra={"tenant_id": tenant_id, "deleted": total})
        return {"deleted": total}
    except Exception as exc:
        logger.exception("catalog.purge_audit_events failed")
        raise self.retry(exc=exc)