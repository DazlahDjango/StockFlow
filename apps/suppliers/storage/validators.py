# apps/suppliers/storage/validators.py

import hashlib
import mimetypes
import os

from django.conf import settings

from apps.suppliers.constants import (
    SUPPLIER_DOCUMENT_ALLOWED_EXTENSIONS,
    SUPPLIER_DOCUMENT_MAX_SIZE_MB,
)
from apps.suppliers.exceptions import SupplierDocumentUploadRejectedError
from apps.suppliers.validators import normalize_text

__all__ = [
    "assert_checksum_available",
    "compute_checksum",
    "detect_mime_type",
    "safe_file_name",
    "validate_allowed_extension",
    "validate_allowed_mime",
    "validate_document_file",
    "validate_file_size",
]


_ALLOWED_MIME_BY_EXTENSION = {
    "pdf": {"application/pdf"},
    "png": {"image/png"},
    "jpg": {"image/jpeg"},
    "jpeg": {"image/jpeg"},
    "webp": {"image/webp"},
    "doc": {"application/msword"},
    "docx": {"application/vnd.openxmlformats-officedocument.wordprocessingml.document"},
    "xls": {"application/vnd.ms-excel"},
    "xlsx": {"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"},
    "csv": {"text/csv", "application/csv", "text/plain"},
    "txt": {"text/plain"},
}


def _max_size_bytes():
    return int(SUPPLIER_DOCUMENT_MAX_SIZE_MB) * 1024 * 1024


def safe_file_name(file_name):
    if not file_name:
        return "document"
    base = os.path.basename(str(file_name))
    cleaned = normalize_text(base) or "document"
    return cleaned.replace(os.sep, "_").replace("/", "_")


def validate_file_size(size):
    if size is None:
        raise SupplierDocumentUploadRejectedError(details={"reason": "size_missing"})
    try:
        numeric = int(size)
    except (TypeError, ValueError):
        raise SupplierDocumentUploadRejectedError(details={"reason": "size_invalid", "size": str(size)})
    if numeric <= 0:
        raise SupplierDocumentUploadRejectedError(details={"reason": "size_zero"})
    if numeric > _max_size_bytes():
        raise SupplierDocumentUploadRejectedError(details={"reason": "size_exceeded", "size_bytes": numeric, "max_bytes": _max_size_bytes()})
    return numeric


def validate_allowed_extension(extension):
    if not extension:
        raise SupplierDocumentUploadRejectedError(details={"reason": "extension_missing"})
    cleaned = str(extension).lower().lstrip(".")
    if cleaned not in SUPPLIER_DOCUMENT_ALLOWED_EXTENSIONS:
        raise SupplierDocumentUploadRejectedError(details={"reason": "extension_not_allowed", "extension": cleaned})
    return cleaned


def detect_mime_type(file_name, *, declared=None):
    if declared:
        return str(declared).strip().lower()
    guessed, _ = mimetypes.guess_type(str(file_name or ""))
    return (guessed or "application/octet-stream").lower()


def validate_allowed_mime(*, extension, mime_type):
    if not extension:
        raise SupplierDocumentUploadRejectedError(details={"reason": "extension_missing"})
    allowed = _ALLOWED_MIME_BY_EXTENSION.get(str(extension).lower())
    if not allowed:
        raise SupplierDocumentUploadRejectedError(details={"reason": "extension_not_allowed", "extension": extension})
    if not mime_type:
        raise SupplierDocumentUploadRejectedError(details={"reason": "mime_missing", "extension": extension})
    cleaned = str(mime_type).lower()
    if cleaned not in allowed:
        raise SupplierDocumentUploadRejectedError(details={"reason": "mime_not_allowed", "extension": extension, "mime_type": cleaned})
    return cleaned


def compute_checksum(file_obj, *, algorithm="sha256", chunk_size=65536):
    if file_obj is None:
        return ""
    hasher = hashlib.new(algorithm)
    position = None
    if hasattr(file_obj, "tell"):
        try:
            position = file_obj.tell()
        except (OSError, ValueError):
            position = None
    if hasattr(file_obj, "seek"):
        try:
            file_obj.seek(0)
        except (OSError, ValueError):
            pass
    for chunk in iter(lambda: file_obj.read(chunk_size), b""):
        if not chunk:
            break
        hasher.update(chunk)
    if position is not None and hasattr(file_obj, "seek"):
        try:
            file_obj.seek(position)
        except (OSError, ValueError):
            pass
    return hasher.hexdigest()


def assert_checksum_available(*, tenant, supplier, checksum, exclude_id=None):
    if not checksum:
        return None
    from apps.suppliers.models import SupplierDocument
    qs = SupplierDocument.objects.for_tenant(tenant).active().filter(checksum=checksum)
    if supplier is not None:
        qs = qs.for_supplier(supplier)
    if exclude_id is not None:
        qs = qs.exclude(pk=exclude_id)
    return not qs.exists()


def validate_document_file(*, file_obj=None, file_name=None, size=None, mime_type=None):
    name = safe_file_name(file_name or getattr(file_obj, "name", "") or "document")
    extension = validate_allowed_extension(os.path.splitext(name)[1])
    resolved_mime = validate_allowed_mime(extension=extension, mime_type=detect_mime_type(name, declared=mime_type))
    resolved_size = validate_file_size(size if size is not None else getattr(file_obj, "size", 0))
    checksum = ""
    if file_obj is not None:
        try:
            checksum = compute_checksum(file_obj)
        except (OSError, ValueError):
            checksum = ""
    return {
        "file_name": name,
        "file_extension": extension,
        "mime_type": resolved_mime,
        "size_bytes": resolved_size,
        "checksum": checksum,
    }