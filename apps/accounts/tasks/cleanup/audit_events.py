from datetime import timedelta

from django.utils import timezone

from apps.accounts.constants import AUDIT_RETENTION_DAYS
from apps.accounts.tasks.base import tenant_task


def beat_schedule():
    return {"accounts.cleanup.audit_events": {"task": "accounts.cleanup.purge_audit_events", "schedule": 86400.0}}


@tenant_task(name="accounts.cleanup.purge_audit_events", max_retries=1, default_retry_delay=300)
def cleanup_old_audit_events(self, tenant_id=None):
    from apps.common.models.audit import AuditEvent
    cutoff = timezone.now() - timedelta(days=AUDIT_RETENTION_DAYS)
    purged, _ = AuditEvent.objects.filter(tenant_id=tenant_id, created_at__lt=cutoff).delete()
    return {"tenant_id": str(tenant_id), "purged": purged}