# apps/suppliers/tests/tasks/test_audit_retention_task.py

from django.utils import timezone

from apps.common.models import AuditEvent
from apps.suppliers.constants import SupplierSettingKey
from apps.suppliers.tasks.audit_retention import purge_old_audit_events
from apps.suppliers.tests.factories import SupplierSettingFactory

__all__ = [
    "test_purge_old_audit_events_removes_expired",
    "test_purge_old_audit_events_keeps_recent",
]


def test_purge_old_audit_events_removes_expired(tenant):
    SupplierSettingFactory(
        tenant=tenant,
        key=SupplierSettingKey.AUDIT_RETENTION_DAYS,
        value=30,
    )
    event = AuditEvent.objects.create(
        tenant=tenant,
        action="update",
        target_type="supplier.supplier",
        target_id="1",
    )
    AuditEvent.objects.filter(pk=event.pk).update(created_at=timezone.now() - timezone.timedelta(days=90))

    purge_old_audit_events()
    assert not AuditEvent.objects.filter(pk=event.pk).exists()


def test_purge_old_audit_events_keeps_recent(tenant):
    SupplierSettingFactory(
        tenant=tenant,
        key=SupplierSettingKey.AUDIT_RETENTION_DAYS,
        value=30,
    )
    event = AuditEvent.objects.create(
        tenant=tenant,
        action="update",
        target_type="supplier.supplier",
        target_id="2",
    )

    purge_old_audit_events()
    assert AuditEvent.objects.filter(pk=event.pk).exists()