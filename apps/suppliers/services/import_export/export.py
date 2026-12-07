# apps/suppliers/services/import_export/export.py

import csv
import io
import json

from django.utils import timezone

from apps.suppliers.constants import SUPPLIER_EXPORT_FIELDS
from apps.suppliers.models import Supplier
from apps.suppliers.services.import_export.serializer import serialize_supplier_rows
from apps.suppliers.services.import_export.validate import validate_export_request
from apps.suppliers.services.permissions import assert_can_export, assert_export_allowed
from apps.suppliers.services.filters import apply_supplier_filters

__all__ = ["export_suppliers_csv", "export_suppliers_json"]


def _collect(context, *, filter_set=None):
    qs = Supplier.objects.for_tenant(context.tenant).active().for_export()
    if filter_set is not None:
        qs = apply_supplier_filters(qs, filter_set)
    return qs


def export_suppliers_csv(*, context, filter_set=None, fields=None, delimiter=",", request=None, metadata=None):
    assert_can_export(context)
    assert_export_allowed(context)
    validate_export_request(filter_set=filter_set)
    queryset = _collect(context, filter_set=filter_set)
    rows = serialize_supplier_rows(suppliers=list(queryset), fields=fields or SUPPLIER_EXPORT_FIELDS)
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(rows[0].keys()) if rows else list(fields or SUPPLIER_EXPORT_FIELDS), delimiter=delimiter)
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    from apps.suppliers.services.audit.supplier_audit import SupplierAudit
    from apps.suppliers.constants import SupplierAuditAction
    SupplierAudit.record(
        event_code=SupplierAuditAction.EXPORT_COMPLETED,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        target_type=SupplierAudit.TARGET_SUPPLIER,
        target_id="",
        metadata={**(metadata or {}), "rows": len(rows), "format": "csv", "generated_at": timezone.now().isoformat()},
        request=request or context.request,
    )
    return {"content": buffer.getvalue(), "row_count": len(rows), "format": "csv"}


def export_suppliers_json(*, context, filter_set=None, fields=None, request=None, metadata=None):
    assert_can_export(context)
    assert_export_allowed(context)
    validate_export_request(filter_set=filter_set)
    queryset = _collect(context, filter_set=filter_set)
    rows = serialize_supplier_rows(suppliers=list(queryset), fields=fields or SUPPLIER_EXPORT_FIELDS)
    payload = {"generated_at": timezone.now().isoformat(), "row_count": len(rows), "results": rows}
    from apps.suppliers.services.audit.supplier_audit import SupplierAudit
    from apps.suppliers.constants import SupplierAuditAction
    SupplierAudit.record(
        event_code=SupplierAuditAction.EXPORT_COMPLETED,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        target_type=SupplierAudit.TARGET_SUPPLIER,
        target_id="",
        metadata={**(metadata or {}), "rows": len(rows), "format": "json", "generated_at": payload["generated_at"]},
        request=request or context.request,
    )
    return {"content": json.dumps(payload, default=str), "row_count": len(rows), "format": "json"}