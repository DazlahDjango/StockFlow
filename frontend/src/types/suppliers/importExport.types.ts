// frontend/src/types/suppliers/importExport.types.ts

export type SupplierExportFormat = "csv" | "json";

export interface SupplierExportRequest {
    format?: SupplierExportFormat;
    fields?: string[];
    filters?: Record<string, unknown>;
}

export interface SupplierExportResponse {
    format: SupplierExportFormat;
    row_count: number;
    content: string;
}

export interface SupplierImportRequest {
    format?: SupplierExportFormat;
    content?: string;
    file?: File;
}

export interface SupplierImportCreatedEntry {
    id: number;
    code: string;
    index: number;
}

export interface SupplierImportErrorEntry {
    index: number;
    code: string | null;
    error: string;
    message: string;
}

export interface SupplierImportResponse {
    created: SupplierImportCreatedEntry[];
    errors: SupplierImportErrorEntry[];
    row_count: number;
}