# apps/suppliers/services/document/write.py

from django.db import transaction
from django.utils import timezone

from apps.suppliers.constants import (
    SupplierAuditAction,
    SupplierDocumentStatus,
    SupplierQuotaKey,
)
from apps.suppliers.exceptions import (
    SupplierDocumentNotFoundError,
    SupplierDocumentUploadRejectedError,
)
from apps.suppliers.models import SupplierDocument, SupplierQuota
from apps.suppliers.services.audit.supplier_audit import SupplierAudit
from apps.suppliers.services.document.validate import (
    validate_document_payload,
    validate_supplier_document_quota,
    validate_supplier_document_storage_quota,
)
from apps.suppliers.services.helpers import build_supplier_snapshot
from apps.suppliers.services.permissions import assert_can_update_supplier, assert_supplier_mutable
from apps.suppliers.storage.validators import compute_checksum, safe_file_name

__all__ = [
    "delete_document",
    "replace_document",
    "restore_document",
    "upload_document",
]


@transaction.atomic
def upload_document(*, context, supplier, file_obj, payload, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    if file_obj is None:
        raise SupplierDocumentUploadRejectedError(details={"reason": "file_missing"})
    validate_supplier_document_quota(tenant=context.tenant, supplier=supplier)
    declared_name = safe_file_name(getattr(file_obj, "name", "") or payload.get("file_name") or "document")
    data = dict(payload or {})
    data["file_name"] = declared_name
    data.setdefault("size_bytes", getattr(file_obj, "size", None))
    data.setdefault("mime_type", getattr(file_obj, "content_type", None))
    if not data.get("checksum"):
        try:
            data["checksum"] = compute_checksum(file_obj)
        except (OSError, ValueError):
            data["checksum"] = ""
    validated = validate_document_payload(tenant=context.tenant, supplier=supplier, payload=data)
    validate_supplier_document_storage_quota(tenant=context.tenant, supplier=supplier, incoming_bytes=validated["size_bytes"])
    document = SupplierDocument(
        tenant=context.tenant,
        supplier=supplier,
        created_by=getattr(context.actor, "user", None),
        updated_by=getattr(context.actor, "user", None),
        status=SupplierDocumentStatus.PENDING,
        **{k: v for k, v in validated.items() if hasattr(SupplierDocument, k)},
    )
    document.file = file_obj
    document.full_clean(exclude=["file"])
    document.save()
    SupplierQuota.objects.increment_usage(context.tenant, SupplierQuotaKey.MAX_DOCUMENTS_PER_SUPPLIER, 1)
    SupplierAudit.record_document(
        document=document,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.DOCUMENT_UPLOADED,
        metadata={**(metadata or {}), "size_bytes": validated["size_bytes"], "checksum": validated.get("checksum", "")},
        request=request or context.request,
    )
    return document


@transaction.atomic
def replace_document(*, context, document, file_obj, payload=None, request=None, metadata=None):
    assert_can_update_supplier(context)
    if document is None:
        raise SupplierDocumentNotFoundError(details={"reason": "document_missing"})
    assert_supplier_mutable(document.supplier)
    if file_obj is None:
        raise SupplierDocumentUploadRejectedError(details={"reason": "file_missing"})
    before = build_supplier_snapshot(document)
    data = dict(payload or {})
    data.setdefault("title", document.title)
    data.setdefault("document_type", document.document_type)
    data["file_name"] = safe_file_name(getattr(file_obj, "name", "") or data.get("file_name") or "document")
    data["size_bytes"] = getattr(file_obj, "size", data.get("size_bytes"))
    data["mime_type"] = getattr(file_obj, "content_type", data.get("mime_type"))
    try:
        data["checksum"] = compute_checksum(file_obj)
    except (OSError, ValueError):
        data["checksum"] = ""
    validated = validate_document_payload(tenant=context.tenant, supplier=document.supplier, payload=data, instance=document)
    validate_supplier_document_storage_quota(
        tenant=context.tenant,
        supplier=document.supplier,
        incoming_bytes=int(validated["size_bytes"]) - int(document.size_bytes or 0),
    )
    replacement = SupplierDocument(
        tenant=context.tenant,
        supplier=document.supplier,
        created_by=getattr(context.actor, "user", None),
        updated_by=getattr(context.actor, "user", None),
        status=SupplierDocumentStatus.PENDING,
        version=(document.version or 1) + 1,
        replaces=document,
        **{k: v for k, v in validated.items() if hasattr(SupplierDocument, k)},
    )
    replacement.file = file_obj
    replacement.full_clean(exclude=["file"])
    replacement.save()
    document.status = SupplierDocumentStatus.PENDING
    document.updated_by = getattr(context.actor, "user", None)
    document.save(update_fields=["status", "updated_by", "updated_at"])
    SupplierQuota.objects.increment_usage(context.tenant, SupplierQuotaKey.MAX_DOCUMENTS_PER_SUPPLIER, 1)
    SupplierAudit.record_document(
        document=replacement,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.DOCUMENT_REPLACED,
        before=before,
        metadata={**(metadata or {}), "replaces_id": str(document.pk)},
        request=request or context.request,
    )
    return replacement


@transaction.atomic
def delete_document(*, context, document, request=None, metadata=None):
    assert_can_update_supplier(context)
    if document is None:
        raise SupplierDocumentNotFoundError(details={"reason": "document_missing"})
    before = build_supplier_snapshot(document)
    document.soft_delete(by=getattr(context.actor, "user", None))
    SupplierQuota.objects.decrement_usage(context.tenant, SupplierQuotaKey.MAX_DOCUMENTS_PER_SUPPLIER, 1)
    SupplierAudit.record_document(
        document=document,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.DOCUMENT_DELETED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return document


@transaction.atomic
def restore_document(*, context, document, request=None, metadata=None):
    assert_can_update_supplier(context)
    if document is None:
        raise SupplierDocumentNotFoundError(details={"reason": "document_missing"})
    if not document.is_deleted:
        return document
    before = build_supplier_snapshot(document)
    document.restore()
    document.updated_by = getattr(context.actor, "user", None)
    document.save(update_fields=["updated_by", "updated_at"])
    SupplierQuota.objects.increment_usage(context.tenant, SupplierQuotaKey.MAX_DOCUMENTS_PER_SUPPLIER, 1)
    SupplierAudit.record_document(
        document=document,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.DOCUMENT_UPLOADED,
        before=before,
        metadata={**(metadata or {}), "restored": True},
        request=request or context.request,
    )
    return document

@transaction.atomic
def update_document_metadata(*, context, document, payload, request=None, metadata=None):
    from apps.suppliers.exceptions import SupplierDocumentNotFoundError
    from apps.suppliers.services.document.validate import validate_document_payload
    from apps.suppliers.services.permissions import assert_can_update_supplier, assert_supplier_mutable

    assert_can_update_supplier(context)
    if document is None:
        raise SupplierDocumentNotFoundError(details={"reason": "document_missing"})
    assert_supplier_mutable(document.supplier)
    before = build_supplier_snapshot(document)
    data = validate_document_payload(tenant=context.tenant, supplier=document.supplier, payload=payload, instance=document)
    editable = {"title", "description", "document_type", "expires_at", "metadata"}
    for field in editable:
        if field in data:
            setattr(document, field, data[field])
    document.updated_by = getattr(context.actor, "user", None)
    document.save(update_fields=[f for f in editable if hasattr(document, f)] + ["updated_by", "updated_at"])
    SupplierAudit.record_document(
        document=document,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.DOCUMENT_UPDATED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return document