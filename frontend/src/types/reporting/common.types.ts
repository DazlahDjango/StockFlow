// frontend/src/types/reporting/common.types.ts

export interface PaginatedResponse<T> {
    count: number;
    page: number;
    page_size: number;
    pages: number;
    has_next: boolean;
    has_previous: boolean;
    results: T[];
}

export interface ApiErrorEnvelope {
    error: {
        code: string;
        message: string;
        status: number;
        details?: Record<string, unknown> | unknown[];
    };
}

export interface ApiEnvelope<T> {
    data: T;
}

export interface ReportScopeParams {
    start_date?: string;
    end_date?: string;
    days?: number;
    warehouse_ids?: number[];
    timezone?: string;
}

export type DecimalString = string;

export interface ReportMeta {
    label: string;
    category: string;
    warehouse_scope: boolean;
    duration_ms: number;
}