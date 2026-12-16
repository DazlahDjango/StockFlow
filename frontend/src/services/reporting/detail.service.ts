// frontend/src/services/reporting/detail.service.ts

import { REPORTING_API } from "@/constants/api/reporting";
import type {
    MovementHistoryParams,
    MovementHistoryRow,
    MovementSummaryData,
    MovementSummaryParams,
    SalesPipelineData,
    SalesSummaryData,
    SalesSummaryParams,
    SupplierPerformanceData,
    SupplierPerformanceParams,
    SupplierSummaryData,
} from "@/types/reporting";
import { paramsToQueryString } from "@/utils/reporting/scope.util";
import { ReportingBaseService, type ReportingRequestOptions } from "./base.service";

export class DetailService extends ReportingBaseService {
    async getMovements(slug: string, params?: MovementHistoryParams, options?: ReportingRequestOptions): Promise<MovementHistoryRow[]> {
        const qs = paramsToQueryString(params as Record<string, string | number | undefined>);
        return this.request<MovementHistoryRow[]>({ url: `${REPORTING_API.detail.movements(slug)}${qs}`, method: "GET" }, options);
    }

    async getMovementsSummary(slug: string, params?: MovementSummaryParams, options?: ReportingRequestOptions): Promise<MovementSummaryData> {
        const qs = paramsToQueryString(params as Record<string, string | number | undefined>);
        return this.request<MovementSummaryData>({ url: `${REPORTING_API.detail.movementsSummary(slug)}${qs}`, method: "GET" }, options);
    }

    async getSalesSummary(slug: string, params?: SalesSummaryParams, options?: ReportingRequestOptions): Promise<SalesSummaryData> {
        const qs = paramsToQueryString(params as Record<string, string | number | undefined>);
        return this.request<SalesSummaryData>({ url: `${REPORTING_API.detail.salesSummary(slug)}${qs}`, method: "GET" }, options);
    }

    async getSalesPipeline(slug: string, params?: SalesSummaryParams, options?: ReportingRequestOptions): Promise<SalesPipelineData> {
        const qs = paramsToQueryString(params as Record<string, string | number | undefined>);
        return this.request<SalesPipelineData>({ url: `${REPORTING_API.detail.salesPipeline(slug)}${qs}`, method: "GET" }, options);
    }

    async getSupplierSummary(slug: string, params?: { days?: number }, options?: ReportingRequestOptions): Promise<SupplierSummaryData> {
        const qs = paramsToQueryString(params as Record<string, string | number | undefined>);
        return this.request<SupplierSummaryData>({ url: `${REPORTING_API.detail.suppliersSummary(slug)}${qs}`, method: "GET" }, options);
    }

    async getSupplierPerformance(slug: string, params?: SupplierPerformanceParams, options?: ReportingRequestOptions): Promise<SupplierPerformanceData> {
        const qs = paramsToQueryString(params as Record<string, string | number | undefined>);
        return this.request<SupplierPerformanceData>({ url: `${REPORTING_API.detail.suppliersPerformance(slug)}${qs}`, method: "GET" }, options);
    }
}

export const detailService = new DetailService();