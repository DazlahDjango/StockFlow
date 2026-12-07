# apps/suppliers/services/import_export/parser.py

import csv
import io
import json

from apps.suppliers.exceptions import SupplierImportError

__all__ = ["parse_csv", "parse_json"]


def parse_csv(*, content, delimiter=",", encoding="utf-8"):
    if content is None:
        raise SupplierImportError(details={"reason": "content_missing", "format": "csv"})
    if isinstance(content, bytes):
        try:
            text = content.decode(encoding)
        except UnicodeDecodeError:
            raise SupplierImportError(details={"reason": "decode_failed", "encoding": encoding})
    else:
        text = str(content)
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    rows = []
    for index, row in enumerate(reader):
        cleaned = {}
        for key, value in row.items():
            if key is None:
                continue
            cleaned[str(key).strip().lower()] = value.strip() if isinstance(value, str) else value
        rows.append(cleaned)
    if not rows:
        raise SupplierImportError(details={"reason": "no_rows", "format": "csv"})
    return rows


def parse_json(*, content):
    if content is None:
        raise SupplierImportError(details={"reason": "content_missing", "format": "json"})
    if isinstance(content, bytes):
        try:
            content = content.decode("utf-8")
        except UnicodeDecodeError:
            raise SupplierImportError(details={"reason": "decode_failed", "encoding": "utf-8"})
    try:
        data = json.loads(content) if isinstance(content, str) else content
    except json.JSONDecodeError as exc:
        raise SupplierImportError(details={"reason": "invalid_json", "error": str(exc)})
    if isinstance(data, dict) and "results" in data:
        data = data["results"]
    if not isinstance(data, list):
        raise SupplierImportError(details={"reason": "not_list", "type": type(data).__name__})
    return data