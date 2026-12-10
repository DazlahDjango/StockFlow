# apps/suppliers/tests/services/test_import_export_services.py

import json

import pytest

from apps.suppliers.services.context import get_context
from apps.suppliers.services.import_export import (
    export_suppliers_csv,
    export_suppliers_json,
    import_suppliers_csv,
    import_suppliers_json,
    parse_csv,
    parse_json,
    serialize_supplier_row,
    serialize_supplier_rows,
    validate_export_request,
    validate_import_payload,
)

__all__ = [
    "test_export_csv_returns_content",
    "test_export_json_returns_content",
    "test_import_csv_creates_suppliers",
    "test_import_json_creates_suppliers",
    "test_import_rejects_empty_rows",
    "test_parse_csv_and_json",
    "test_serialize_supplier_row",
    "test_validate_export_request_raises",
    "test_validate_import_payload_raises",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def test_export_csv_returns_content(actor, tenant, supplier):
    result = export_suppliers_csv(context=_ctx(actor, tenant))
    assert result["format"] == "csv"
    assert result["row_count"] >= 1
    assert "code" in result["content"].splitlines()[0]


def test_export_json_returns_content(actor, tenant, supplier):
    result = export_suppliers_json(context=_ctx(actor, tenant))
    payload = json.loads(result["content"])
    assert payload["row_count"] >= 1


def test_import_csv_creates_suppliers(actor, tenant):
    csv_content = "name,code,slug\nImport Co,IMP-001,import-co\nImport Co 2,IMP-002,import-co-2\n"
    result = import_suppliers_csv(context=_ctx(actor, tenant), content=csv_content)
    assert len(result["created"]) == 2
    assert result["errors"] == []


def test_import_json_creates_suppliers(actor, tenant):
    rows = [{"name": "Json Co", "code": "JSON-001", "slug": "json-co"}]
    result = import_suppliers_json(context=_ctx(actor, tenant), content=json.dumps(rows))
    assert len(result["created"]) == 1


def test_import_rejects_empty_rows(actor, tenant):
    from apps.suppliers.exceptions import SupplierImportError
    with pytest.raises(SupplierImportError):
        import_suppliers_csv(context=_ctx(actor, tenant), content="")


def test_parse_csv_and_json():
    rows = parse_csv(content="name,code,slug\nA,A-1,a-1\n")
    assert rows == [{"name": "A", "code": "A-1", "slug": "a-1"}]
    data = parse_json(content=json.dumps([{"name": "B"}]))
    assert data == [{"name": "B"}]


def test_serialize_supplier_row(supplier):
    row = serialize_supplier_row(supplier=supplier)
    assert str(row["id"]) == str(supplier.pk)
    assert row["code"] == supplier.code


def test_validate_export_request_raises():
    from apps.suppliers.exceptions import SupplierExportError
    with pytest.raises(SupplierExportError):
        validate_export_request(requested_rows=10_000_000)


def test_validate_import_payload_raises():
    from apps.suppliers.exceptions import SupplierImportError
    with pytest.raises(SupplierImportError):
        validate_import_payload(rows=[])