# apps/suppliers/services/import_export/import_.py

from django.db import transaction

from apps.suppliers.constants import SupplierAuditAction
from apps.suppliers.exceptions import SupplierImportError
from apps.suppliers.services.audit.supplier_audit import SupplierAudit
from apps.suppliers.services.import_export.parser import parse_csv, parse_json
from apps.suppliers.services.import_export.validate import validate_import_payload
from apps.suppliers.services.permissions import assert_can_import, assert_import_allowed
from apps.suppliers.services.supplier import create_supplier

__all__ = ["import_suppliers_csv", "import_suppliers_json"]


def _run_import(*, context, rows, request=None, metadata=None):
    validate_import_payload(rows=rows)
    SupplierAudit.record(
        event_code=SupplierAuditAction.IMPORT_STARTED,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        target_type=SupplierAudit.TARGET_SUPPLIER,
        target_id="",
        metadata={**(metadata or {}), "rows": len(rows)},
        request=request or context.request,
    )
    created = []
    errors = []
    for index, row in enumerate(rows):
        try:
            supplier = create_supplier(context=context, payload=row, request=request, metadata={**(metadata or {}), "import_index": index})
            created.append({"id": str(supplier.pk), "code": supplier.code, "index": index})
        except Exception as exc:
            errors.append({"index": index, "code": row.get("code"), "error": getattr(exc, "code", exc.__class__.__name__), "message": str(exc)})
    SupplierAudit.record(
        event_code=SupplierAuditAction.IMPORT_COMPLETED if not errors else SupplierAuditAction.IMPORT_FAILED,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        target_type=SupplierAudit.TARGET_SUPPLIER,
        target_id="",
        metadata={**(metadata or {}), "created": len(created), "errors": len(errors)},
        request=request or context.request,
    )
    return {"created": created, "errors": errors, "row_count": len(rows)}


def import_suppliers_csv(*, context, content, delimiter=",", request=None, metadata=None):
    assert_can_import(context)
    assert_import_allowed(context)
    rows = parse_csv(content=content, delimiter=delimiter)
    with transaction.atomic():
        return _run_import(context=context, rows=rows, request=request, metadata=metadata)


def import_suppliers_json(*, context, content, request=None, metadata=None):
    assert_can_import(context)
    assert_import_allowed(context)
    rows = parse_json(content=content)
    with transaction.atomic():
        return _run_import(context=context, rows=rows, request=request, metadata=metadata)