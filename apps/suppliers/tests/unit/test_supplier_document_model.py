# apps/suppliers/tests/unit/test_supplier_document_model.py

from django.utils import timezone

from apps.suppliers.constants import SupplierDocumentStatus, SupplierDocumentType

__all__ = [
    "test_document_defaults",
    "test_document_is_expired_property",
    "test_document_is_pending_review_property",
]


def test_document_defaults(supplier_document):
    assert supplier_document.status == SupplierDocumentStatus.PENDING
    assert supplier_document.document_type == SupplierDocumentType.CONTRACT
    assert supplier_document.is_verified is False
    assert supplier_document.version == 1


def test_document_is_expired_property(supplier_document):
    assert supplier_document.is_expired is False
    supplier_document.expires_at = timezone.now().date() - timezone.timedelta(days=1)
    assert supplier_document.is_expired is True


def test_document_is_pending_review_property(supplier_document):
    assert supplier_document.is_pending_review is True
    supplier_document.status = SupplierDocumentStatus.APPROVED
    assert supplier_document.is_pending_review is False