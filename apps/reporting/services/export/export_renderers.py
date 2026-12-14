# apps/reporting/services/export/export_renderers.py
import csv
import io

__all__ = ["render_csv", "render_xlsx", "render_pdf", "render", "ExportRendererError"]


class ExportRendererError(Exception):
    pass


def _coerce_columns(columns, rows):
    if columns:
        return list(columns)
    seen = []
    for row in rows:
        if isinstance(row, dict):
            for key in row.keys():
                if key not in seen:
                    seen.append(key)
    return seen


def _coerce_rows(rows):
    if isinstance(rows, dict):
        for key in ("rows", "items", "results", "series", "segments", "data"):
            value = rows.get(key)
            if isinstance(value, (list, tuple)):
                return list(value)
        return [rows]
    if isinstance(rows, (list, tuple)):
        return list(rows)
    return [rows]


def _cell(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return value
    return str(value)


def render_csv(rows, *, columns=None, filename=None, delimiter=",", include_header=True):
    data = _coerce_rows(rows)
    cols = _coerce_columns(columns, data)
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=delimiter, quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    if include_header and cols:
        writer.writerow(cols)
    for row in data:
        if isinstance(row, dict):
            writer.writerow([_cell(row.get(col)) for col in cols])
        else:
            writer.writerow([_cell(v) for v in row])
    content = buffer.getvalue().encode("utf-8")
    return {
        "content": content,
        "content_type": "text/csv; charset=utf-8",
        "file_name": filename or "export.csv",
        "file_size": len(content),
        "row_count": len(data),
    }


def render_xlsx(rows, *, columns=None, filename=None, sheet_name="Report"):
    try:
        from openpyxl import Workbook
    except ImportError as exc:
        raise ExportRendererError("openpyxl is required for XLSX export.") from exc
    data = _coerce_rows(rows)
    cols = _coerce_columns(columns, data)
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = (sheet_name or "Report")[:31]
    if cols:
        sheet.append(cols)
    for row in data:
        if isinstance(row, dict):
            sheet.append([_cell(row.get(col)) for col in cols])
        else:
            sheet.append([_cell(v) for v in row])
    for idx, col in enumerate(cols, start=1):
        letter = sheet.cell(row=1, column=idx).column_letter
        sheet.column_dimensions[letter].width = max(12, min(48, len(str(col)) + 4))
    buffer = io.BytesIO()
    workbook.save(buffer)
    content = buffer.getvalue()
    return {
        "content": content,
        "content_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "file_name": filename or "export.xlsx",
        "file_size": len(content),
        "row_count": len(data),
    }


def render_pdf(rows, *, columns=None, filename=None, title="Report", subtitle=""):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import mm
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
        from reportlab.lib import colors
    except ImportError as exc:
        raise ExportRendererError("reportlab is required for PDF export.") from exc
    data = _coerce_rows(rows)
    cols = _coerce_columns(columns, data)
    buffer = io.BytesIO()
    styles = getSampleStyleSheet()
    document = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=15 * mm, bottomMargin=15 * mm)
    story = [Paragraph(title or "Report", styles["Title"])]
    if subtitle:
        story.append(Paragraph(subtitle, styles["Normal"]))
    story.append(Spacer(1, 6 * mm))
    if data and cols:
        table_rows = [cols]
        for row in data:
            if isinstance(row, dict):
                table_rows.append([_cell(row.get(col)) for col in cols])
            else:
                table_rows.append([_cell(v) for v in row])
        table = Table(table_rows, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1D1530")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#F5F3FF")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#382A4B")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F5FC")]),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        story.append(table)
    else:
        story.append(Paragraph("No data available.", styles["Normal"]))
    document.build(story)
    content = buffer.getvalue()
    return {
        "content": content,
        "content_type": "application/pdf",
        "file_name": filename or "export.pdf",
        "file_size": len(content),
        "row_count": len(data),
    }


def render(export_format, rows, *, columns=None, filename=None, **kwargs):
    fmt = (export_format or "").lower()
    if fmt == "csv":
        return render_csv(rows, columns=columns, filename=filename, **kwargs)
    if fmt == "xlsx":
        return render_xlsx(rows, columns=columns, filename=filename, **kwargs)
    if fmt == "pdf":
        return render_pdf(rows, columns=columns, filename=filename, **kwargs)
    raise ExportRendererError(f"Unsupported export format: {export_format!r}.")