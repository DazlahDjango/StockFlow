from datetime import timedelta

from celery import shared_task
from django.db import transaction
from django.utils import timezone

from apps.common.constants import AuditAction
from apps.common.services.audit import record_audit
from apps.tenants.constants import TenantStatus
from apps.tenants.models import Tenant


@shared_task(bind=True, max_retries=3, default_retry_delay=600)
def purge_archived_tenants(self, retention_days=90):
    cutoff = timezone.now() - timedelta(days=retention_days)
    candidates = list(Tenant.objects.filter(status=TenantStatus.ARCHIVED, archived_at__lte=cutoff).values_list("id", flat=True)[:50])
    purged = 0
    for tenant_id in candidates:
        try:
            with transaction.atomic():
                tenant = Tenant.objects.select_for_update().filter(pk=tenant_id, status=TenantStatus.ARCHIVED).first()
                if tenant is None:
                    continue
                snapshot = {"id": tenant.pk, "slug": tenant.slug, "name": tenant.name, "status": tenant.status}
                record_audit(action=AuditAction.DELETE, target=None, target_type="tenants.tenant", target_id=str(tenant.pk), before=snapshot, actor=None, tenant=tenant, tenant_required=True)
                tenant.delete()
                purged += 1
        except Exception as exc:
            raise self.retry(exc=exc)
    return {"checked": len(candidates), "purged": purged, "retention_days": retention_days}