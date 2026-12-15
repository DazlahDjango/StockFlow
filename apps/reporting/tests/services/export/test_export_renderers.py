# apps/reporting/tests/services/export/test_export_renderers.py
import pytest

from apps.reporting.services.export.export_renderers import (
    ExportRendererError,
    render,
    render_csv,
    render_pdf,
    render_xlsx,
)

__all__ = []


def test_render_csv_basic():
    rows = [{"a": 1, "b": "x"}, {"a": 2, "b": "y"}]
    result = render_csv(rows)
    assert result["content_type"].startswith("text/csv")
    assert result["row_count"] == 2
    text = result["content"].decode("utf-8")
    assert "a,b" in text
    assert "1,x" in text
    assert "2,y" in text


def test_render_csv_custom_columns():
    rows = [{"a": 1, "b": 2, "c": 3}]
    result = render_csv(rows, columns=["a", "c"])
    text = result["content"].decode("utf-8")
    assert "a,c" in text
    assert ",2," not in text


def test_render_csv_empty_rows():
    result = render_csv([])
    assert result["row_count"] == 0


def test_render_csv_non_dict_rows():
    rows = [[1, 2], [3, 4]]
    result = render_csv(rows, columns=["col1", "col2"])
    text = result["content"].decode("utf-8")
    assert "col1,col2" in text
    assert "1,2" in text


def test_render_csv_boolean_and_none_cells():
    rows = [{"a": True, "b": None, "c": False}]
    result = render_csv(rows)
    text = result["content"].decode("utf-8")
    assert "true,,false" in text


def test_render_xlsx_produces_bytes():
    rows = [{"a": 1, "b": 2}]
    try:
        result = render_xlsx(rows)
    except ExportRendererError:
        pytest.skip("openpyxl not installed")
    assert result["content_type"].startswith("application/vnd.openxmlformats")
    assert result["row_count"] == 1
    assert result["content"][:2] == b"PK"


def test_render_xlsx_empty():
    try:
        result = render_xlsx([])
    except ExportRendererError:
        pytest.skip("openpyxl not installed")
    assert result["row_count"] == 0


def test_render_pdf_produces_bytes():
    rows = [{"a": 1, "b": 2}]
    try:
        result = render_pdf(rows, title="Test Report")
    except ExportRendererError:
        pytest.skip("reportlab not installed")
    assert result["content_type"] == "application/pdf"
    assert result["content"][:4] == b"%PDF"


def test_render_pdf_empty_rows():
    try:
        result = render_pdf([], title="Empty")
    except ExportRendererError:
        pytest.skip("reportlab not installed")
    assert result["row_count"] == 0


def test_render_dispatch_csv():
    result = render("csv", [{"a": 1}])
    assert result["content_type"].startswith("text/csv")


def test_render_dispatch_unknown_format_raises():
    with pytest.raises(ExportRendererError):
        render("docx", [{"a": 1}])


def test_render_dispatch_case_insensitive():
    result = render("CSV", [{"a": 1}])
    assert result["content_type"].startswith("text/csv")


def test_render_csv_dict_with_rows_key():
    result = render_csv({"rows": [{"a": 1}, {"a": 2}]})
    assert result["row_count"] == 2


def test_render_csv_dict_scalar_wraps():
    result = render_csv({"total": 5, "active": 3})
    assert result["row_count"] == 1