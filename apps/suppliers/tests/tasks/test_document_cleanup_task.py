# apps/suppliers/tests/tasks/test_document_cleanup_task.py

from django.utils import timezone

from apps.suppliers.tasks.document_cleanup import purge_orphan_documents

__all__ = [
    "test_purge_orphan_documents_removes_soft_deleted",
    "test_purge_orphan_documents_keeps_recent",
]


def test_purge_orphan_documents_removes_soft_deleted(supplier_document):
    supplier_document.soft_delete()
    supplier_document.deleted_at = timezone.now() - timezone.timedelta(days=60)
    supplier_document.save(update_fields=["deleted_at"])
    supplier_document_id = supplier_document.pk

    result = purge_orphan_documents(grace_days=30)

    from apps.suppliers.models import SupplierDocument
    assert not SupplierDocument.all_objects.filter(pk=supplier_document_id).exists()
    assert result["purged"] >= 1


def test_purge_orphan_documents_keeps_recent(supplier_document):
    supplier_document.soft_delete()
    supplier_document.deleted_at = timezone.now()
    supplier_document.save(update_fields=["deleted_at"])
    supplier_document_id = supplier_document.pk

    purge_orphan_documents(grace_days=30)

    from apps.suppliers.models import SupplierDocument
    assert SupplierDocument.all_objects.filter(pk=supplier_document_id).exists()