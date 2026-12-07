# apps/suppliers/tasks/audit_retention.py

from celery import shared_task
from django.utils import timezone

from apps.common.models import AuditEvent
from apps.suppliers.constants import SUPPLIER_AUDIT_RETENTION_DAYS, SupplierSettingKey
from apps.suppliers.models import SupplierSetting

__all__ = ["purge_old_audit_events"]


@shared_task(bind=True, name="suppliers.tasks.audit_retention.purge_old_audit_events")
def purge_old_audit_events(self):
    purged = 0
    for tenant_id in AuditEvent.objects.filter(target_type__startswith="supplier.").values_list("tenant_id", flat=True).distinct():
        if tenant_id is None:
            continue
        from apps.tenants.models import Tenant
        tenant = Tenant.objects.filter(pk=tenant_id).first()
        if tenant is None:
            continue
        retention = SupplierSetting.objects.get_value(tenant, SupplierSettingKey.AUDIT_RETENTION_DAYS, default=SUPPLIER_AUDIT_RETENTION_DAYS)
        try:
            retention_days = int(retention)
        except (TypeError, ValueError):
            retention_days = SUPPLIER_AUDIT_RETENTION_DAYS
        cutoff = timezone.now() - timezone.timedelta(days=retention_days)
        deleted, _ = AuditEvent.objects.filter(tenant=tenant, target_type__startswith="supplier.", created_at__lt=cutoff).delete()
        purged += deleted
    return {"status": "ok", "purged": purged}