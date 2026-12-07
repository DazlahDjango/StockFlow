# apps/suppliers/services/import_export/serializer.py

from apps.suppliers.constants import SUPPLIER_EXPORT_FIELDS
from apps.suppliers.services.helpers import _serialize_for_diff

__all__ = ["serialize_supplier_row", "serialize_supplier_rows"]


def _field_value(supplier, field_name):
    value = getattr(supplier, field_name, None)
    return _serialize_for_diff(value)


def serialize_supplier_row(*, supplier, fields=None):
    if supplier is None:
        return {}
    requested = tuple(fields) if fields else SUPPLIER_EXPORT_FIELDS
    row = {}
    for name in requested:
        row[name] = _field_value(supplier, name)
    return row


def serialize_supplier_rows(*, suppliers, fields=None):
    return [serialize_supplier_row(supplier=s, fields=fields) for s in suppliers or []]