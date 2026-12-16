// frontend/src/store/reporting/types.ts

import type { ExportJob, ExportJobStatus, MovementHistoryRow, ReportRunResponse, SavedReport } from "@/types/reporting";
import type { SavedReportVisibility } from "@/constants/api/reporting";

export interface DashboardState {
    kpi: { data: import("@/types/reporting").KpiData | null; loading: boolean; error: string | null; lastFetchedAt: number | null };
    inventoryOverview: { data: import("@/types/reporting").InventoryOverviewData | null; loading: boolean; error: string | null; lastFetchedAt: number | null };
    stockByLocation: { data: import("@/types/reporting").StockByLocationData | null; loading: boolean; error: string | null; lastFetchedAt: number | null };
    stockByCategory: { data: import("@/types/reporting").StockByCategoryData | null; loading: boolean; error: string | null; lastFetchedAt: number | null };
    lowStock: { data: import("@/types/reporting").LowStockData | null; loading: boolean; error: string | null; lastFetchedAt: number | null };
    topMoving: { data: import("@/types/reporting").TopMovingData | null; loading: boolean; error: string | null; lastFetchedAt: number | null };
    purchaseOrderSummary: { data: import("@/types/reporting").PurchaseOrderSummaryData | null; loading: boolean; error: string | null; lastFetchedAt: number | null };
    stockSummary: { data: import("@/types/reporting").StockSummaryData | null; loading: boolean; error: string | null; lastFetchedAt: number | null };
    recentActivity: { data: import("@/types/reporting").RecentActivityData | null; loading: boolean; error: string | null; lastFetchedAt: number | null };
    warehouseUtilization: { data: import("@/types/reporting").WarehouseUtilizationData | null; loading: boolean; error: string | null; lastFetchedAt: number | null };
    composite: { data: import("@/types/reporting").DashboardCompositeData | null; loading: boolean; error: string | null; lastFetchedAt: number | null };
    activePanel: string | null;
}

export interface DetailState {
    movements: { items: MovementHistoryRow[]; loading: boolean; error: string | null };
    movementsSummary: { data: import("@/types/reporting").MovementSummaryData | null; loading: boolean; error: string | null };
    salesSummary: { data: import("@/types/reporting").SalesSummaryData | null; loading: boolean; error: string | null };
    salesPipeline: { data: import("@/types/reporting").SalesPipelineData | null; loading: boolean; error: string | null };
    supplierSummary: { data: import("@/types/reporting").SupplierSummaryData | null; loading: boolean; error: string | null };
    supplierPerformance: { data: import("@/types/reporting").SupplierPerformanceData | null; loading: boolean; error: string | null };
}

export interface ExecutionState {
    lastReportKey: string | null;
    result: ReportRunResponse<unknown> | null;
    loading: boolean;
    error: string | null;
    runningKeys: Record<string, boolean>;
}

export interface ExportState {
    list: ExportJob[];
    listLoading: boolean;
    listError: string | null;
    current: ExportJob | null;
    currentLoading: boolean;
    currentError: string | null;
    status: ExportJobStatus | null;
    statusLoading: boolean;
    createLoading: boolean;
    createError: string | null;
    cancelLoading: boolean;
    cancelError: string | null;
    deleteLoading: boolean;
    deleteError: string | null;
    downloadLoading: boolean;
    downloadError: string | null;
    polledJobId: number | null;
    pollingActive: boolean;
}

export interface SavedReportState {
    list: SavedReport[];
    listLoading: boolean;
    listError: string | null;
    current: SavedReport | null;
    currentLoading: boolean;
    currentError: string | null;
    createLoading: boolean;
    createError: string | null;
    updateLoading: boolean;
    updateError: string | null;
    deleteLoading: boolean;
    deleteError: string | null;
    shareLoading: boolean;
    shareError: string | null;
    runLoading: boolean;
    runError: string | null;
    lastRunResult: unknown | null;
    visibilityFilter: SavedReportVisibility | null;
    categoryFilter: string | null;
    reportKeyFilter: string | null;
}

export interface ReportingState {
    dashboard: DashboardState;
    detail: DetailState;
    execution: ExecutionState;
    exports: ExportState;
    savedReports: SavedReportState;
}