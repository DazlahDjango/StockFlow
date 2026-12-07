# apps/suppliers/tasks/supplier_archive_cleanup.py

from celery import shared_task
from django.utils import timezone

from apps.suppliers.constants import SupplierSettingKey, SupplierStatus
from apps.suppliers.models import Supplier, SupplierSetting

__all__ = ["purge_archived_suppliers"]


@shared_task(bind=True, name="suppliers.tasks.supplier_archive_cleanup.purge_archived_suppliers")
def purge_archived_suppliers(self):
    deleted = 0
    for supplier in Supplier.objects.filter(status=SupplierStatus.ARCHIVED, is_deleted=False).iterator():
        retention_days = SupplierSetting.objects.get_value(supplier.tenant, SupplierSettingKey.ARCHIVE_RETENTION_DAYS, default=None)
        try:
            retention_days = int(retention_days) if retention_days is not None else None
        except (TypeError, ValueError):
            retention_days = None
        if retention_days is None:
            continue
        cutoff = timezone.now() - timezone.timedelta(days=retention_days)
        if supplier.archived_at and supplier.archived_at < cutoff:
            supplier.soft_delete(by=None)
            deleted += 1
    return {"status": "ok", "purged": deleted}