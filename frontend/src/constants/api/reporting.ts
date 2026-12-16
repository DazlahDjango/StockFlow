// frontend/src/constants/api/reporting.ts

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";

export const reportingTenantBase = (tenantSlug: string): string => `${API_BASE}/t/${tenantSlug}/reporting/`;

export const reportingDashboardBase = (tenantSlug: string): string => `${reportingTenantBase(tenantSlug)}dashboard/`;

export const reportingDetailBase = (tenantSlug: string): string => `${reportingTenantBase(tenantSlug)}detail/`;

export const reportingExportsBase = (tenantSlug: string): string => `${reportingTenantBase(tenantSlug)}exports/`;

export const reportingSavedReportsBase = (tenantSlug: string): string => `${reportingTenantBase(tenantSlug)}saved-reports/`;

export const REPORTING_API = {
    dashboard: {
        composite: (slug: string) => `${reportingDashboardBase(slug)}`,
        kpi: (slug: string) => `${reportingDashboardBase(slug)}kpi/`,
        inventoryOverview: (slug: string) => `${reportingDashboardBase(slug)}inventory-overview/`,
        stockByLocation: (slug: string) => `${reportingDashboardBase(slug)}stock-by-location/`,
        stockByCategory: (slug: string) => `${reportingDashboardBase(slug)}stock-by-category/`,
        lowStock: (slug: string) => `${reportingDashboardBase(slug)}low-stock/`,
        topMoving: (slug: string) => `${reportingDashboardBase(slug)}top-moving/`,
        purchaseOrderSummary: (slug: string) => `${reportingDashboardBase(slug)}purchase-order-summary/`,
        stockSummary: (slug: string) => `${reportingDashboardBase(slug)}stock-summary/`,
        recentActivity: (slug: string) => `${reportingDashboardBase(slug)}recent-activity/`,
        warehouseUtilization: (slug: string) => `${reportingDashboardBase(slug)}warehouse-utilization/`,
    },
    detail: {
        movements: (slug: string) => `${reportingDetailBase(slug)}movements/`,
        movementsSummary: (slug: string) => `${reportingDetailBase(slug)}movements/summary/`,
        salesSummary: (slug: string) => `${reportingDetailBase(slug)}sales/summary/`,
        salesPipeline: (slug: string) => `${reportingDetailBase(slug)}sales/pipeline/`,
        suppliersSummary: (slug: string) => `${reportingDetailBase(slug)}suppliers/summary/`,
        suppliersPerformance: (slug: string) => `${reportingDetailBase(slug)}suppliers/performance/`,
    },
    execution: {
        run: (slug: string) => `${reportingTenantBase(slug)}run/`,
    },
    exports: {
        list: (slug: string) => `${reportingExportsBase(slug)}`,
        create: (slug: string) => `${reportingExportsBase(slug)}create/`,
        detail: (slug: string, jobId: number | string) => `${reportingExportsBase(slug)}${jobId}/`,
        status: (slug: string, jobId: number | string) => `${reportingExportsBase(slug)}${jobId}/status/`,
        download: (slug: string, jobId: number | string) => `${reportingExportsBase(slug)}${jobId}/download/`,
        cancel: (slug: string, jobId: number | string) => `${reportingExportsBase(slug)}${jobId}/cancel/`,
        delete: (slug: string, jobId: number | string) => `${reportingExportsBase(slug)}${jobId}/delete/`,
    },
    savedReports: {
        list: (slug: string) => `${reportingSavedReportsBase(slug)}`,
        create: (slug: string) => `${reportingSavedReportsBase(slug)}`,
        detail: (slug: string, savedReportId: number | string) => `${reportingSavedReportsBase(slug)}${savedReportId}/`,
        run: (slug: string, savedReportId: number | string) => `${reportingSavedReportsBase(slug)}${savedReportId}/run/`,
        share: (slug: string, savedReportId: number | string) => `${reportingSavedReportsBase(slug)}${savedReportId}/share/`,
        unshare: (slug: string, savedReportId: number | string) => `${reportingSavedReportsBase(slug)}${savedReportId}/unshare/`,
        setDefault: (slug: string, savedReportId: number | string) => `${reportingSavedReportsBase(slug)}${savedReportId}/set-default/`,
    },
} as const;

export const REPORTING_QUERY_KEYS = {
    dashboardComposite: (slug: string, params?: string) => ["reporting", slug, "dashboard", "composite", params] as const,
    dashboardKpi: (slug: string, params?: string) => ["reporting", slug, "dashboard", "kpi", params] as const,
    dashboardInventoryOverview: (slug: string, params?: string) => ["reporting", slug, "dashboard", "inventory-overview", params] as const,
    dashboardStockByLocation: (slug: string, params?: string) => ["reporting", slug, "dashboard", "stock-by-location", params] as const,
    dashboardStockByCategory: (slug: string, params?: string) => ["reporting", slug, "dashboard", "stock-by-category", params] as const,
    dashboardLowStock: (slug: string, params?: string) => ["reporting", slug, "dashboard", "low-stock", params] as const,
    dashboardTopMoving: (slug: string, params?: string) => ["reporting", slug, "dashboard", "top-moving", params] as const,
    dashboardPurchaseOrderSummary: (slug: string, params?: string) => ["reporting", slug, "dashboard", "purchase-order-summary", params] as const,
    dashboardStockSummary: (slug: string, params?: string) => ["reporting", slug, "dashboard", "stock-summary", params] as const,
    dashboardRecentActivity: (slug: string, params?: string) => ["reporting", slug, "dashboard", "recent-activity", params] as const,
    dashboardWarehouseUtilization: (slug: string, params?: string) => ["reporting", slug, "dashboard", "warehouse-utilization", params] as const,
    detailMovements: (slug: string, params?: string) => ["reporting", slug, "detail", "movements", params] as const,
    detailMovementsSummary: (slug: string, params?: string) => ["reporting", slug, "detail", "movements", "summary", params] as const,
    detailSalesSummary: (slug: string, params?: string) => ["reporting", slug, "detail", "sales", "summary", params] as const,
    detailSalesPipeline: (slug: string, params?: string) => ["reporting", slug, "detail", "sales", "pipeline", params] as const,
    detailSuppliersSummary: (slug: string, params?: string) => ["reporting", slug, "detail", "suppliers", "summary", params] as const,
    detailSuppliersPerformance: (slug: string, params?: string) => ["reporting", slug, "detail", "suppliers", "performance", params] as const,
    executionRun: (slug: string, reportKey: string, params?: string) => ["reporting", slug, "run", reportKey, params] as const,
    exportsList: (slug: string, params?: string) => ["reporting", slug, "exports", "list", params] as const,
    exportDetail: (slug: string, jobId: number | string) => ["reporting", slug, "exports", "detail", jobId] as const,
    exportStatus: (slug: string, jobId: number | string) => ["reporting", slug, "exports", "status", jobId] as const,
    savedReportsList: (slug: string, params?: string) => ["reporting", slug, "saved-reports", "list", params] as const,
    savedReportDetail: (slug: string, savedReportId: number | string) => ["reporting", slug, "saved-reports", "detail", savedReportId] as const,
} as const;

export const EXPORT_FORMATS = ["csv", "xlsx", "pdf"] as const;
export type ExportFormat = (typeof EXPORT_FORMATS)[number];
export const EXPORT_FORMAT_LABELS: Record<ExportFormat, string> = { csv: "CSV", xlsx: "XLSX", pdf: "PDF" };

export const EXPORT_STATUSES = ["pending", "running", "completed", "failed", "cancelled"] as const;
export type ExportStatus = (typeof EXPORT_STATUSES)[number];
export const EXPORT_STATUS_LABELS: Record<ExportStatus, string> = { pending: "Pending", running: "Running", completed: "Completed", failed: "Failed", cancelled: "Cancelled" };
export const EXPORT_STATUS_TERMINAL: readonly ExportStatus[] = ["completed", "failed", "cancelled"] as const;

export const SAVED_REPORT_VISIBILITIES = ["private", "role", "tenant"] as const;
export type SavedReportVisibility = (typeof SAVED_REPORT_VISIBILITIES)[number];
export const SAVED_REPORT_VISIBILITY_LABELS: Record<SavedReportVisibility, string> = { private: "Private", role: "Shared with role", tenant: "Shared with tenant" };

export const REPORT_CATEGORIES = ["dashboard", "accounts", "inventory", "procurement", "sales", "suppliers", "warehouse", "catalog", "tenants", "activity", "reporting", "finance"] as const;
export type ReportCategory = (typeof REPORT_CATEGORIES)[number];

export const REPORTING_DEFAULT_DAYS = 30;
export const REPORTING_MAX_DAYS = 3660;
export const REPORTING_EXPORT_MAX_ROWS = 100000;
export const REPORTING_EXPORT_DEFAULT_RETENTION_DAYS = 7;
export const REPORTING_EXPORT_MAX_RETENTION_DAYS = 90;
export const REPORTING_ACTIVITY_DEFAULT_LIMIT = 20;
export const REPORTING_ACTIVITY_MAX_LIMIT = 200;

export const REPORTING_STORAGE_KEYS = {
    dateRange: "reporting.dateRange",
    warehouseScope: "reporting.warehouseScope",
    lastReportKey: "reporting.lastReportKey",
} as const;