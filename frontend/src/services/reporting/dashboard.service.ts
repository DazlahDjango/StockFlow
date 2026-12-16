import { REPORTING_API } from "@/constants/api/reporting";
import type {
    DashboardCompositeData,
    DashboardCompositeParams,
    InventoryOverviewData,
    KpiData,
    LowStockData,
    PurchaseOrderSummaryData,
    RecentActivityData,
    StockByCategoryData,
    StockByLocationData,
    StockSummaryData,
    TopMovingData,
    WarehouseUtilizationData,
} from "@/types/reporting";
import { paramsToQueryString } from "@/utils/reporting/scope.util";
import { ReportingBaseService, type ReportingRequestOptions } from "./base.service";

export class DashboardService extends ReportingBaseService {
    async getComposite(slug: string, params?: DashboardCompositeParams, options?: ReportingRequestOptions): Promise<DashboardCompositeData> {
        const qs = paramsToQueryString(params as Record<string, string | number | undefined>);
        return this.request<DashboardCompositeData>({ url: `${REPORTING_API.dashboard.composite(slug)}${qs}`, method: "GET" }, options);
    }

    async getKpi(slug: string, params?: { days?: number }, options?: ReportingRequestOptions): Promise<KpiData> {
        const qs = paramsToQueryString(params as Record<string, string | number | undefined>);
        return this.request<KpiData>({ url: `${REPORTING_API.dashboard.kpi(slug)}${qs}`, method: "GET" }, options);
    }

    async getInventoryOverview(slug: string, params?: { days?: number }, options?: ReportingRequestOptions): Promise<InventoryOverviewData> {
        const qs = paramsToQueryString(params as Record<string, string | number | undefined>);
        return this.request<InventoryOverviewData>({ url: `${REPORTING_API.dashboard.inventoryOverview(slug)}${qs}`, method: "GET" }, options);
    }

    async getStockByLocation(slug: string, options?: ReportingRequestOptions): Promise<StockByLocationData> {
        return this.request<StockByLocationData>({ url: REPORTING_API.dashboard.stockByLocation(slug), method: "GET" }, options);
    }

    async getStockByCategory(slug: string, options?: ReportingRequestOptions): Promise<StockByCategoryData> {
        return this.request<StockByCategoryData>({ url: REPORTING_API.dashboard.stockByCategory(slug), method: "GET" }, options);
    }

    async getLowStock(slug: string, params?: { threshold?: number; limit?: number }, options?: ReportingRequestOptions): Promise<LowStockData> {
        const qs = paramsToQueryString(params as Record<string, string | number | undefined>);
        return this.request<LowStockData>({ url: `${REPORTING_API.dashboard.lowStock(slug)}${qs}`, method: "GET" }, options);
    }

    async getTopMoving(slug: string, params?: { days?: number; limit?: number }, options?: ReportingRequestOptions): Promise<TopMovingData> {
        const qs = paramsToQueryString(params as Record<string, string | number | undefined>);
        return this.request<TopMovingData>({ url: `${REPORTING_API.dashboard.topMoving(slug)}${qs}`, method: "GET" }, options);
    }

    async getPurchaseOrderSummary(slug: string, params?: { days?: number }, options?: ReportingRequestOptions): Promise<PurchaseOrderSummaryData> {
        const qs = paramsToQueryString(params as Record<string, string | number | undefined>);
        return this.request<PurchaseOrderSummaryData>({ url: `${REPORTING_API.dashboard.purchaseOrderSummary(slug)}${qs}`, method: "GET" }, options);
    }

    async getStockSummary(slug: string, params?: { days?: number }, options?: ReportingRequestOptions): Promise<StockSummaryData> {
        const qs = paramsToQueryString(params as Record<string, string | number | undefined>);
        return this.request<StockSummaryData>({ url: `${REPORTING_API.dashboard.stockSummary(slug)}${qs}`, method: "GET" }, options);
    }

    async getRecentActivity(slug: string, params?: { limit?: number }, options?: ReportingRequestOptions): Promise<RecentActivityData> {
        const qs = paramsToQueryString(params as Record<string, string | number | undefined>);
        return this.request<RecentActivityData>({ url: `${REPORTING_API.dashboard.recentActivity(slug)}${qs}`, method: "GET" }, options);
    }

    async getWarehouseUtilization(slug: string, options?: ReportingRequestOptions): Promise<WarehouseUtilizationData> {
        return this.request<WarehouseUtilizationData>({ url: REPORTING_API.dashboard.warehouseUtilization(slug), method: "GET" }, options);
    }
}

export const dashboardService = new DashboardService();