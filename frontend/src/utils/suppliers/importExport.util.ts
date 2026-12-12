// frontend/src/utils/suppliers/importExport.util.ts

import type { SupplierImportErrorEntry, SupplierImportResponse } from "../../types/suppliers";

export function triggerBrowserDownload(content: string, filename: string, mime = "text/plain"): void {
    const blob = new Blob([content], { type: mime });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = filename;
    document.body.appendChild(anchor);
    anchor.click();
    document.body.removeChild(anchor);
    URL.revokeObjectURL(url);
}

export function downloadSupplierExport(content: string, format: "csv" | "json", baseName = "suppliers"): void {
    const timestamp = new Date().toISOString().replace(/[:.]/g, "-");
    const extension = format === "csv" ? "csv" : "json";
    const mime = format === "csv" ? "text/csv" : "application/json";
    triggerBrowserDownload(content, `${baseName}_${timestamp}.${extension}`, mime);
}

export function summarizeImportResult(result: SupplierImportResponse): string {
    const created = result.created?.length ?? 0;
    const errors = result.errors?.length ?? 0;
    return `Imported ${created} supplier${created === 1 ? "" : "s"} · ${errors} error${errors === 1 ? "" : "s"}`;
}

export function formatImportErrors(errors: SupplierImportErrorEntry[]): Array<{ index: number; code: string; message: string }> {
    return (errors ?? []).map((entry) => ({ index: entry.index, code: entry.code ?? "", message: entry.message }));
}

export function parseCsvContent(content: string, delimiter = ","): Array<Record<string, string>> {
    const lines = content.split(/\r?\n/).filter((line) => line.trim().length > 0);
    if (lines.length === 0) return [];
    const headerLine = lines[0] ?? "";
    const header = splitCsvLine(headerLine, delimiter);
    return lines.slice(1).map((line) => {
        const cells = splitCsvLine(line, delimiter);
        const row: Record<string, string> = {};
        header.forEach((key, index) => {
            row[key.trim().toLowerCase()] = (cells[index] ?? "").trim();
        });
        return row;
    });
}

function splitCsvLine(line: string, delimiter: string): string[] {
    const result: string[] = [];
    let current = "";
    let inQuotes = false;
    for (let i = 0; i < line.length; i += 1) {
        const char = line[i] ?? "";
        if (char === "\"") {
            if (inQuotes && line[i + 1] === "\"") {
                current += "\"";
                i += 1;
            } else {
                inQuotes = !inQuotes;
            }
        } else if (char === delimiter && !inQuotes) {
            result.push(current);
            current = "";
        } else {
            current += char;
        }
    }
    result.push(current);
    return result;
}

export function buildExportFilename(format: "csv" | "json"): string {
    const timestamp = new Date().toISOString().slice(0, 19).replace(/[:T]/g, "-");
    return `suppliers_${timestamp}.${format}`;
}