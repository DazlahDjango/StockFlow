# apps/suppliers/storage/paths.py

import os
import uuid
from datetime import datetime

from apps.suppliers.constants import (
    SUPPLIER_DOCUMENT_ALLOWED_EXTENSIONS,
    SUPPLIER_DOCUMENT_MAX_SIZE_MB,
    SUPPLIER_DOCUMENT_QUARANTINE_PATH,
    SUPPLIER_DOCUMENT_STORAGE_PATH,
    SUPPLIER_EXPORT_STORAGE_PATH,
    SUPPLIER_IMPORT_STORAGE_PATH,
)
from apps.suppliers.exceptions import SupplierValidationError
from apps.suppliers.validators import normalize_text

__all__ = [
    "build_document_path",
    "build_export_path",
    "build_import_path",
    "build_quarantine_path",
    "build_tenant_prefix",
    "resolve_extension",
]


def _tenant_segment(tenant):
    if tenant is None:
        raise SupplierValidationError(details={"reason": "tenant_required", "scope": "storage"})
    tenant_id = getattr(tenant, "pk", None)
    if not tenant_id:
        raise SupplierValidationError(details={"reason": "tenant_id_missing", "scope": "storage"})
    return str(tenant_id)


def _supplier_segment(supplier):
    if supplier is None:
        raise SupplierValidationError(details={"reason": "supplier_required", "scope": "storage"})
    supplier_id = getattr(supplier, "pk", None)
    if not supplier_id:
        raise SupplierValidationError(details={"reason": "supplier_id_missing", "scope": "storage"})
    return str(supplier_id)


def _sanitize_segment(value):
    text = normalize_text(value)
    if not text:
        return ""
    return "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in text)


def resolve_extension(file_name):
    if not file_name:
        return ""
    base = os.path.basename(str(file_name))
    if "." not in base:
        return ""
    return base.rsplit(".", 1)[1].lower().strip(".")


def build_tenant_prefix(tenant):
    return f"suppliers/{_tenant_segment(tenant)}"


def build_document_path(*, tenant, supplier, file_name, timestamp=None):
    tenant_id = _tenant_segment(tenant)
    supplier_id = _supplier_segment(supplier)
    now = timestamp or datetime.utcnow()
    safe_name = _sanitize_segment(os.path.splitext(os.path.basename(str(file_name or "document")))[0]) or "document"
    extension = resolve_extension(file_name)
    if extension and extension not in SUPPLIER_DOCUMENT_ALLOWED_EXTENSIONS:
        raise SupplierValidationError(details={"reason": "extension_not_allowed", "extension": extension})
    token = uuid.uuid4().hex
    template = SUPPLIER_DOCUMENT_STORAGE_PATH.format(tenant_id=tenant_id, supplier_id=supplier_id)
    filename = f"{safe_name}_{now.strftime('%Y%m%d%H%M%S')}_{token}"
    if extension:
        filename = f"{filename}.{extension}"
    return f"{template}/{filename}"


def build_quarantine_path(*, tenant, supplier, file_name, timestamp=None):
    tenant_id = _tenant_segment(tenant)
    supplier_id = _supplier_segment(supplier)
    now = timestamp or datetime.utcnow()
    safe_name = _sanitize_segment(os.path.splitext(os.path.basename(str(file_name or "document")))[0]) or "document"
    extension = resolve_extension(file_name)
    token = uuid.uuid4().hex
    template = SUPPLIER_DOCUMENT_QUARANTINE_PATH.format(tenant_id=tenant_id, supplier_id=supplier_id)
    filename = f"{safe_name}_{now.strftime('%Y%m%d%H%M%S')}_{token}"
    if extension:
        filename = f"{filename}.{extension}"
    return f"{template}/{filename}"


def build_export_path(*, tenant, extension="csv", timestamp=None):
    tenant_id = _tenant_segment(tenant)
    now = timestamp or datetime.utcnow()
    token = uuid.uuid4().hex
    template = SUPPLIER_EXPORT_STORAGE_PATH.format(tenant_id=tenant_id)
    extension = (extension or "csv").lower().lstrip(".")
    return f"{template}/suppliers_{now.strftime('%Y%m%d%H%M%S')}_{token}.{extension}"


def build_import_path(*, tenant, file_name, timestamp=None):
    tenant_id = _tenant_segment(tenant)
    now = timestamp or datetime.utcnow()
    safe_name = _sanitize_segment(os.path.splitext(os.path.basename(str(file_name or "import")))[0]) or "import"
    extension = resolve_extension(file_name)
    token = uuid.uuid4().hex
    template = SUPPLIER_IMPORT_STORAGE_PATH.format(tenant_id=tenant_id)
    filename = f"{safe_name}_{now.strftime('%Y%m%d%H%M%S')}_{token}"
    if extension:
        filename = f"{filename}.{extension}"
    return f"{template}/{filename}"