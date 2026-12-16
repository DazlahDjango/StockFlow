// frontend/src/types/reporting/export.types.ts

import type { ExportFormat, ExportStatus } from "../../constants/api/reporting";

export interface ExportJob {
    id: number;
    report_key: string;
    report_name: string;
    format: ExportFormat;
    status: ExportStatus;
    row_count: number;
    file_name: string;
    file_size: number | null;
    content_type: string;
    error_message: string;
    started_at: string | null;
    completed_at: string | null;
    expires_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface ExportJobCreateRequest {
    report_key: string;
    format: ExportFormat;
    params?: Record<string, unknown>;
    retention_days?: number;
    idempotency_key?: string;
}

export interface ExportJobStatus {
    job_id: string;
    task_id: string;
    status: ExportStatus;
}

export interface ExportListParams {
    status?: ExportStatus;
    report_key?: string;
}

export interface ExportDownloadPayload {
    blob: Blob;
    file_name: string;
    content_type: string;
    file_size: number;
}