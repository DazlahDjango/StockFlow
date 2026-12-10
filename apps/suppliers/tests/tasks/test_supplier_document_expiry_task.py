# apps/suppliers/tests/tasks/test_supplier_document_expiry_task.py

from django.utils import timezone

from apps.suppliers.constants import SupplierDocumentStatus
from apps.suppliers.tasks.supplier_document_expiry import expire_documents

__all__ = [
    "test_expire_documents_marks_expired",
    "test_expire_documents_skips_future",
]


def test_expire_documents_marks_expired(supplier_document):
    supplier_document.status = SupplierDocumentStatus.APPROVED
    supplier_document.expires_at = timezone.now().date() - timezone.timedelta(days=1)
    supplier_document.save()

    expire_documents()
    supplier_document.refresh_from_db()
    assert supplier_document.status == SupplierDocumentStatus.EXPIRED


def test_expire_documents_skips_future(supplier_document):
    supplier_document.status = SupplierDocumentStatus.APPROVED
    supplier_document.expires_at = timezone.now().date() + timezone.timedelta(days=30)
    supplier_document.save()

    expire_documents()
    supplier_document.refresh_from_db()
    assert supplier_document.status == SupplierDocumentStatus.APPROVED