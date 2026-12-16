// frontend/src/services/reporting/execution.service.ts

import { REPORTING_API } from "@/constants/api/reporting";
import type { ReportRunRequest, ReportRunResponse } from "@/types/reporting";
import { ReportingBaseService, type ReportingRequestOptions } from "./base.service";

export class ExecutionService extends ReportingBaseService {
    async run<T = unknown>(slug: string, payload: ReportRunRequest, options?: ReportingRequestOptions): Promise<ReportRunResponse<T>> {
        return this.request<ReportRunResponse<T>>({
            url: REPORTING_API.execution.run(slug),
            method: "POST",
            data: payload,
        }, options);
    }
}

export const executionService = new ExecutionService();