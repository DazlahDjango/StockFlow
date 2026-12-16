// frontend/src/types/reporting/savedReport.types.ts — patched (add owner_id)

import type { SavedReportVisibility } from "../../constants/api/reporting";

export interface SavedReport {
    id: number;
    owner_id: number | null;
    report_key: string;
    name: string;
    description: string;
    category: string;
    visibility: SavedReportVisibility;
    shared_with_roles: string[] | null;
    parameters: Record<string, unknown> | null;
    filters: Record<string, unknown> | null;
    is_default: boolean;
    run_count: number;
    last_run_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface SavedReportCreateRequest {
    report_key: string;
    name: string;
    description?: string;
    category?: string;
    visibility?: SavedReportVisibility;
    parameters?: Record<string, unknown> | null;
    filters?: Record<string, unknown> | null;
    is_default?: boolean;
    shared_with_roles?: string[] | null;
}

export interface SavedReportUpdateRequest {
    name?: string;
    description?: string;
    category?: string;
    visibility?: SavedReportVisibility;
    parameters?: Record<string, unknown> | null;
    filters?: Record<string, unknown> | null;
    is_default?: boolean;
    shared_with_roles?: string[] | null;
}

export interface SavedReportShareRequest {
    roles?: string[] | null;
}

export interface SavedReportListParams {
    report_key?: string;
    category?: string;
    visibility?: SavedReportVisibility;
}