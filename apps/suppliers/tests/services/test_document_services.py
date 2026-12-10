# apps/suppliers/tests/services/test_document_services.py

import pytest

from apps.suppliers.constants import SupplierDocumentStatus
from apps.suppliers.exceptions import (
    SupplierDocumentNotFoundError,
    SupplierDocumentStateTransitionError,
)
from apps.suppliers.services.context import get_context
from apps.suppliers.services.document import (
    approve_document,
    delete_document,
    expire_document,
    get_document,
    list_documents,
    list_expired_documents,
    list_expiring_documents,
    list_pending_documents,
    log_document_download,
    reject_document,
    replace_document,
    restore_document,
    update_document_metadata,
    upload_document,
    verify_document,
)

__all__ = [
    "test_upload_document_persists",
    "test_update_document_metadata",
    "test_approve_document",
    "test_reject_document",
    "test_expire_document",
    "test_verify_document",
    "test_delete_and_restore_document",
    "test_replace_document",
    "test_list_documents",
    "test_list_pending_expiring_expired",
    "test_log_document_download",
    "test_approve_rejects_invalid_state",
    "test_get_document_raises_not_found",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def _file():
    from django.core.files.uploadedfile import SimpleUploadedFile
    return SimpleUploadedFile("contract.txt", b"contract-content", content_type="text/plain")


def test_upload_document_persists(actor, tenant, supplier):
    document = upload_document(
        context=_ctx(actor, tenant),
        supplier=supplier,
        file_obj=_file(),
        payload={"title": "Supply Contract", "document_type": "contract"},
    )
    assert document.pk is not None
    assert document.status == SupplierDocumentStatus.PENDING


def test_update_document_metadata(actor, tenant, supplier_document):
    updated = update_document_metadata(
        context=_ctx(actor, supplier_document.tenant),
        document=supplier_document,
        payload={"title": "Renamed Contract"},
    )
    assert updated.title == "Renamed Contract"


def test_approve_document(actor, tenant, supplier_document):
    approved = approve_document(context=_ctx(actor, supplier_document.tenant), document=supplier_document)
    assert approved.status == SupplierDocumentStatus.APPROVED
    assert approved.is_verified is True


def test_reject_document(actor, tenant, supplier_document):
    rejected = reject_document(context=_ctx(actor, supplier_document.tenant), document=supplier_document, reason="Blurry scan")
    assert rejected.status == SupplierDocumentStatus.REJECTED
    assert rejected.rejection_reason == "Blurry scan"


def test_expire_document(actor, tenant, supplier_document):
    from django.utils import timezone
    supplier_document.status = SupplierDocumentStatus.APPROVED
    supplier_document.expires_at = timezone.now().date() - timezone.timedelta(days=1)
    supplier_document.save()
    expired = expire_document(context=_ctx(actor, supplier_document.tenant), document=supplier_document)
    assert expired.status == SupplierDocumentStatus.EXPIRED


def test_verify_document(actor, tenant, supplier_document):
    verified = verify_document(context=_ctx(actor, supplier_document.tenant), document=supplier_document)
    assert verified.is_verified is True


def test_delete_and_restore_document(actor, tenant, supplier_document):
    delete_document(context=_ctx(actor, supplier_document.tenant), document=supplier_document)
    supplier_document.refresh_from_db()
    assert supplier_document.is_deleted is True
    restored = restore_document(context=_ctx(actor, supplier_document.tenant), document=supplier_document)
    assert restored.is_deleted is False


def test_replace_document(actor, tenant, supplier_document):
    replacement = replace_document(
        context=_ctx(actor, supplier_document.tenant),
        document=supplier_document,
        file_obj=_file(),
        payload={"title": "Contract v2"},
    )
    assert replacement.pk != supplier_document.pk
    assert replacement.version == supplier_document.version + 1


def test_list_documents(actor, tenant, supplier_document):
    results = list_documents(context=_ctx(actor, supplier_document.tenant), supplier=supplier_document.supplier)
    assert any(d.pk == supplier_document.pk for d in results)


def test_list_pending_expiring_expired(actor, tenant, supplier_document):
    context = _ctx(actor, supplier_document.tenant)
    assert any(d.pk == supplier_document.pk for d in list_pending_documents(context=context, supplier=supplier_document.supplier))
    assert list_expiring_documents(context=context, supplier=supplier_document.supplier, days=30) is not None
    assert list_expired_documents(context=context, supplier=supplier_document.supplier) is not None


def test_log_document_download(actor, tenant, supplier_document):
    context = _ctx(actor, supplier_document.tenant)
    assert log_document_download(context=context, document=supplier_document) is True


def test_approve_rejects_invalid_state(actor, tenant, supplier_document):
    supplier_document.status = SupplierDocumentStatus.APPROVED
    supplier_document.save()
    with pytest.raises(SupplierDocumentStateTransitionError):
        approve_document(context=_ctx(actor, supplier_document.tenant), document=supplier_document)


def test_get_document_raises_not_found(actor, tenant):
    with pytest.raises(SupplierDocumentNotFoundError):
        get_document(context=_ctx(actor, tenant), document_id=999_999_999)