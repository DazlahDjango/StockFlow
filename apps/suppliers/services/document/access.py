# apps/suppliers/services/document/access.py

from django.urls import reverse

from apps.suppliers.constants import SupplierAuditAction
from apps.suppliers.exceptions import SupplierDocumentNotFoundError, SupplierPermissionDenied
from apps.suppliers.models import SupplierDocument
from apps.suppliers.services.audit.supplier_audit import SupplierAudit
from apps.suppliers.services.permissions import assert_can_view_supplier, assert_context

__all__ = [
    "build_document_download_url",
    "log_document_download",
    "resolve_document_file_path",
]


def resolve_document_file_path(*, context, document):
    assert_context(context)
    if document is None:
        raise SupplierDocumentNotFoundError(details={"reason": "document_missing"})
    if document.tenant_id != context.tenant.pk:
        raise SupplierPermissionDenied(details={"reason": "tenant_mismatch"})
    if not document.file or not getattr(document.file, "name", ""):
        raise SupplierDocumentNotFoundError(details={"reason": "file_missing", "document_id": str(document.pk)})
    return document.file.name


def build_document_download_url(*, context, document):
    path = resolve_document_file_path(context=context, document=document)
    try:
        return reverse("suppliers-v1:document-download", kwargs={"tenant_slug": context.tenant.slug, "document_id": str(document.pk)})
    except Exception:
        return path


def log_document_download(*, context, document, request=None, metadata=None):
    assert_can_view_supplier(context)
    if document is None:
        raise SupplierDocumentNotFoundError(details={"reason": "document_missing"})
    SupplierAudit.record_document(
        document=document,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.DOCUMENT_DOWNLOADED,
        metadata=metadata,
        request=request or context.request,
    )
    return True