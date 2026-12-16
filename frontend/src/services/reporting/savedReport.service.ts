// frontend/src/services/reporting/savedReport.service.ts

import { REPORTING_API } from "@/constants/api/reporting";
import type {
    SavedReport,
    SavedReportCreateRequest,
    SavedReportListParams,
    SavedReportShareRequest,
    SavedReportUpdateRequest,
} from "@/types/reporting";
import { paramsToQueryString } from "@/utils/reporting/scope.util";
import { ReportingBaseService, type ReportingRequestOptions } from "./base.service";

export class SavedReportService extends ReportingBaseService {
    async list(slug: string, params?: SavedReportListParams, options?: ReportingRequestOptions): Promise<SavedReport[]> {
        const qs = paramsToQueryString(params as Record<string, string | undefined>);
        return this.request<SavedReport[]>({ url: `${REPORTING_API.savedReports.list(slug)}${qs}`, method: "GET" }, options);
    }

    async create(slug: string, payload: SavedReportCreateRequest, options?: ReportingRequestOptions): Promise<SavedReport> {
        return this.request<SavedReport>({ url: REPORTING_API.savedReports.create(slug), method: "POST", data: payload }, options);
    }

    async detail(slug: string, savedReportId: number | string, options?: ReportingRequestOptions): Promise<SavedReport> {
        return this.request<SavedReport>({ url: REPORTING_API.savedReports.detail(slug, savedReportId), method: "GET" }, options);
    }

    async update(slug: string, savedReportId: number | string, payload: SavedReportUpdateRequest, options?: ReportingRequestOptions): Promise<SavedReport> {
        return this.request<SavedReport>({ url: REPORTING_API.savedReports.detail(slug, savedReportId), method: "PATCH", data: payload }, options);
    }

    async remove(slug: string, savedReportId: number | string, options?: ReportingRequestOptions): Promise<void> {
        return this.requestVoid({ url: REPORTING_API.savedReports.detail(slug, savedReportId), method: "DELETE" }, options);
    }

    async share(slug: string, savedReportId: number | string, payload: SavedReportShareRequest, options?: ReportingRequestOptions): Promise<SavedReport> {
        return this.request<SavedReport>({ url: REPORTING_API.savedReports.share(slug, savedReportId), method: "POST", data: payload }, options);
    }

    async unshare(slug: string, savedReportId: number | string, options?: ReportingRequestOptions): Promise<SavedReport> {
        return this.request<SavedReport>({ url: REPORTING_API.savedReports.unshare(slug, savedReportId), method: "POST" }, options);
    }

    async setDefault(slug: string, savedReportId: number | string, options?: ReportingRequestOptions): Promise<SavedReport> {
        return this.request<SavedReport>({ url: REPORTING_API.savedReports.setDefault(slug, savedReportId), method: "POST" }, options);
    }

    async run<T = unknown>(slug: string, savedReportId: number | string, options?: ReportingRequestOptions): Promise<{ result: T }> {
        return this.request<{ result: T }>({ url: REPORTING_API.savedReports.run(slug, savedReportId), method: "POST" }, options);
    }
}

export const savedReportService = new SavedReportService();