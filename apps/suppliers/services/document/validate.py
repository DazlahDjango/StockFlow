# apps/suppliers/services/document/validate.py

from apps.suppliers.constants import (
    SUPPLIER_DOCUMENT_STATUS_TRANSITIONS,
    SupplierDocumentStatus,
    SupplierDocumentType,
    SupplierQuotaKey,
)
from apps.suppliers.exceptions import (
    SupplierDocumentConflictError,
    SupplierDocumentExpiredError,
    SupplierDocumentNotFoundError,
    SupplierDocumentStateTransitionError,
    SupplierDocumentUploadRejectedError,
    SupplierQuotaExceededError,
    SupplierValidationError,
)
from apps.suppliers.models import SupplierDocument, SupplierQuota
from apps.suppliers.storage.validators import (
    assert_checksum_available,
    safe_file_name,
    validate_allowed_extension,
    validate_allowed_mime,
    validate_file_size,
)
from apps.suppliers.validators import normalize_text

__all__ = [
    "ensure_document_checksum_unique",
    "validate_document_payload",
    "validate_document_status_transition",
    "validate_supplier_document_quota",
    "validate_supplier_document_storage_quota",
]


def validate_supplier_document_quota(*, tenant, supplier):
    if supplier is None:
        raise SupplierValidationError(details={"reason": "supplier_required"})
    if not SupplierQuota.objects.has_capacity(tenant, SupplierQuotaKey.MAX_DOCUMENTS_PER_SUPPLIER, increment=1):
        raise SupplierQuotaExceededError(details={"key": SupplierQuotaKey.MAX_DOCUMENTS_PER_SUPPLIER, "supplier_id": str(supplier.pk)})
    return True


def validate_supplier_document_storage_quota(*, tenant, supplier, incoming_bytes):
    if supplier is None:
        raise SupplierValidationError(details={"reason": "supplier_required"})
    try:
        incoming = int(incoming_bytes or 0)
    except (TypeError, ValueError):
        incoming = 0
    if incoming <= 0:
        return True
    limit_mb = SupplierQuota.objects.get_limit(tenant, SupplierQuotaKey.MAX_STORAGE_MB)
    if limit_mb is None:
        return True
    try:
        limit_bytes = int(limit_mb) * 1024 * 1024
    except (TypeError, ValueError):
        return True
    current_bytes = SupplierDocument.objects.total_storage_bytes_for_supplier(supplier)
    if current_bytes + incoming > limit_bytes:
        raise SupplierQuotaExceededError(
            details={
                "key": SupplierQuotaKey.MAX_STORAGE_MB,
                "supplier_id": str(supplier.pk),
                "current_bytes": current_bytes,
                "incoming_bytes": incoming,
                "limit_bytes": limit_bytes,
            }
        )
    return True


def ensure_document_checksum_unique(*, tenant, supplier, checksum, exclude_id=None):
    if not checksum:
        return None
    is_free = assert_checksum_available(tenant=tenant, supplier=supplier, checksum=checksum, exclude_id=exclude_id)
    if not is_free:
        raise SupplierDocumentConflictError(details={"reason": "duplicate_checksum", "checksum": checksum})
    return checksum


def validate_document_payload(*, tenant, supplier, payload, instance=None):
    data = dict(payload or {})
    title = normalize_text(data.get("title") or getattr(instance, "title", ""))
    if not title:
        raise SupplierValidationError(details={"reason": "title_required"})
    data["title"] = title
    document_type = data.get("document_type") or getattr(instance, "document_type", SupplierDocumentType.OTHER)
    if document_type not in SupplierDocumentType.values:
        raise SupplierValidationError(details={"reason": "invalid_document_type", "document_type": document_type})
    data["document_type"] = document_type
    file_name = safe_file_name(data.get("file_name") or getattr(instance, "file_name", "") or "document")
    extension = validate_allowed_extension(data.get("file_extension") or getattr(instance, "file_extension", "") or file_name.rsplit(".", 1)[-1])
    resolved_mime = validate_allowed_mime(extension=extension, mime_type=data.get("mime_type") or getattr(instance, "mime_type", ""))
    size_bytes = validate_file_size(data.get("size_bytes") or getattr(instance, "size_bytes", None))
    data["file_name"] = file_name
    data["file_extension"] = extension
    data["mime_type"] = resolved_mime
    data["size_bytes"] = size_bytes
    if data.get("expires_at") and instance is None:
        from apps.suppliers.validators import validate_document_expiry
        validate_document_expiry(data["expires_at"])
    checksum = data.get("checksum")
    if checksum:
        ensure_document_checksum_unique(tenant=tenant, supplier=supplier, checksum=checksum, exclude_id=getattr(instance, "pk", None))
    return data


def validate_document_status_transition(*, document, target_status):
    if document is None:
        raise SupplierDocumentNotFoundError(details={"reason": "document_missing"})
    if target_status not in SupplierDocumentStatus.values:
        raise SupplierDocumentStateTransitionError(details={"reason": "unknown_status", "target_status": target_status})
    allowed = SUPPLIER_DOCUMENT_STATUS_TRANSITIONS.get(document.status, frozenset())
    if target_status not in allowed:
        raise SupplierDocumentStateTransitionError(
            details={"from_status": document.status, "to_status": target_status, "allowed": sorted(allowed)}
        )
    if document.status == SupplierDocumentStatus.APPROVED and target_status == SupplierDocumentStatus.EXPIRED and not document.is_expired:
        raise SupplierDocumentStateTransitionError(details={"reason": "not_yet_expired", "document_id": str(document.pk)})
    if target_status == SupplierDocumentStatus.APPROVED and document.is_expired:
        raise SupplierDocumentExpiredError(details={"reason": "already_expired", "document_id": str(document.pk)})
    return True