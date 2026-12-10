# apps/suppliers/tests/tasks/test_supplier_archive_cleanup_task.py

from django.utils import timezone

from apps.suppliers.constants import SupplierStatus
from apps.suppliers.tasks.supplier_archive_cleanup import purge_archived_suppliers

__all__ = [
    "test_purge_archived_suppliers_soft_deletes_expired",
    "test_purge_archived_suppliers_keeps_recent",
]


def test_purge_archived_suppliers_soft_deletes_expired(supplier):
    supplier.status = SupplierStatus.ARCHIVED
    supplier.archived_at = timezone.now() - timezone.timedelta(days=400)
    supplier.save()

    purge_archived_suppliers()
    supplier.refresh_from_db()
    assert supplier.is_deleted is True


def test_purge_archived_suppliers_keeps_recent(supplier):
    supplier.status = SupplierStatus.ARCHIVED
    supplier.archived_at = timezone.now()
    supplier.save()

    purge_archived_suppliers()
    supplier.refresh_from_db()
    assert supplier.is_deleted is False