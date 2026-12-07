# apps/suppliers/services/import_export/validate.py

from apps.suppliers.constants import (
    SUPPLIER_EXPORT_MAX_ROWS,
    SUPPLIER_IMPORT_MAX_ROWS,
)
from apps.suppliers.exceptions import SupplierExportError, SupplierImportError, SupplierValidationError

__all__ = ["validate_export_request", "validate_import_payload"]


def validate_export_request(*, filter_set=None, requested_rows=None):
    if requested_rows is not None:
        try:
            rows = int(requested_rows)
        except (TypeError, ValueError):
            raise SupplierExportError(details={"reason": "invalid_row_count", "value": str(requested_rows)})
        if rows > SUPPLIER_EXPORT_MAX_ROWS:
            raise SupplierExportError(details={"reason": "row_limit_exceeded", "limit": SUPPLIER_EXPORT_MAX_ROWS, "requested": rows})
    if filter_set is not None and getattr(filter_set, "page_size", None) and int(filter_set.page_size) > SUPPLIER_EXPORT_MAX_ROWS:
        raise SupplierExportError(details={"reason": "page_size_exceeded", "limit": SUPPLIER_EXPORT_MAX_ROWS})
    return True


def validate_import_payload(*, rows):
    if rows is None:
        raise SupplierImportError(details={"reason": "rows_missing"})
    if not isinstance(rows, list):
        raise SupplierImportError(details={"reason": "rows_not_list", "type": type(rows).__name__})
    if len(rows) == 0:
        raise SupplierImportError(details={"reason": "rows_empty"})
    if len(rows) > SUPPLIER_IMPORT_MAX_ROWS:
        raise SupplierImportError(details={"reason": "row_limit_exceeded", "limit": SUPPLIER_IMPORT_MAX_ROWS, "actual": len(rows)})
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise SupplierImportError(details={"reason": "row_not_dict", "index": index})
    return True