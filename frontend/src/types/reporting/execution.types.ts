// frontend/src/types/reporting/execution.types.ts

import type { ReportMeta } from "./common.types";

export interface ReportRunRequest {
    report_key: string;
    params?: Record<string, unknown>;
    include_meta?: boolean;
}

export interface ReportRunResponse<T = unknown> {
    report_key: string;
    result: T;
    meta?: ReportMeta;
}