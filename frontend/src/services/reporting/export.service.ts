// frontend/src/services/reporting/export.service.ts

import { REPORTING_API } from "@/constants/api/reporting";
import type {
    ExportDownloadPayload,
    ExportJob,
    ExportJobCreateRequest,
    ExportJobStatus,
    ExportListParams,
} from "@/types/reporting";
import { paramsToQueryString } from "@/utils/reporting/scope.util";
import { ReportingBaseService, type ReportingRequestOptions } from "./base.service";

const inferFileName = (headers: Record<string, string>, fallback: string): string => {
    const disposition = headers["content-disposition"] ?? headers["Content-Disposition"] ?? "";
    const match = /filename\*?=(?:UTF-8'')?"?([^";]+)"?/i.exec(disposition);
    if (match && match[1]) return decodeURIComponent(match[1]);
    return fallback;
};

export class ExportService extends ReportingBaseService {
    async list(slug: string, params?: ExportListParams, options?: ReportingRequestOptions): Promise<ExportJob[]> {
        const qs = paramsToQueryString(params as Record<string, string | undefined>);
        return this.request<ExportJob[]>({ url: `${REPORTING_API.exports.list(slug)}${qs}`, method: "GET" }, options);
    }

    async create(slug: string, payload: ExportJobCreateRequest, options?: ReportingRequestOptions): Promise<ExportJob> {
        return this.request<ExportJob>({ url: REPORTING_API.exports.create(slug), method: "POST", data: payload }, options);
    }

    async detail(slug: string, jobId: number | string, options?: ReportingRequestOptions): Promise<ExportJob> {
        return this.request<ExportJob>({ url: REPORTING_API.exports.detail(slug, jobId), method: "GET" }, options);
    }

    async status(slug: string, jobId: number | string, options?: ReportingRequestOptions): Promise<ExportJobStatus> {
        return this.request<ExportJobStatus>({ url: REPORTING_API.exports.status(slug, jobId), method: "GET" }, options);
    }

    async cancel(slug: string, jobId: number | string, options?: ReportingRequestOptions): Promise<ExportJob> {
        return this.request<ExportJob>({ url: REPORTING_API.exports.cancel(slug, jobId), method: "POST" }, options);
    }

    async remove(slug: string, jobId: number | string, options?: ReportingRequestOptions): Promise<void> {
        return this.requestVoid({ url: REPORTING_API.exports.delete(slug, jobId), method: "DELETE" }, options);
    }

    async download(slug: string, jobId: number | string, fallbackFileName: string, options?: ReportingRequestOptions): Promise<ExportDownloadPayload> {
        const { blob, headers } = await this.requestBlob({ url: REPORTING_API.exports.download(slug, jobId), method: "GET" }, options);
        const file_name = inferFileName(headers, fallbackFileName);
        const content_type = headers["content-type"] ?? headers["Content-Type"] ?? "application/octet-stream";
        return { blob, file_name, content_type, file_size: blob.size };
    }
}

export const exportService = new ExportService();