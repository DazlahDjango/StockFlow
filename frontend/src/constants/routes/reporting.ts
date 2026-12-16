// frontend/src/constants/routes/reporting.ts

export const REPORTING_ROUTES = {
    root: "reporting",
    dashboard: "dashboard",
    reports: "reports",
    reportDetail: "reports/:reportKey",
    movements: "detail/movements",
    salesAnalytics: "detail/sales",
    supplierAnalytics: "detail/suppliers",
    procurementAnalytics: "detail/procurement",
    inventoryAnalytics: "detail/inventory",
    activity: "activity",
    exports: "exports",
    savedReports: "saved-reports",
    savedReportDetail: "saved-reports/:savedReportId",
} as const;

export const reportingPaths = {
    root: (slug: string) => `/t/${slug}/reporting`,
    dashboard: (slug: string) => `/t/${slug}/reporting/dashboard`,
    reports: (slug: string) => `/t/${slug}/reporting/reports`,
    reportDetail: (slug: string, reportKey: string) => `/t/${slug}/reporting/reports/${reportKey}`,
    movements: (slug: string) => `/t/${slug}/reporting/detail/movements`,
    salesAnalytics: (slug: string) => `/t/${slug}/reporting/detail/sales`,
    supplierAnalytics: (slug: string) => `/t/${slug}/reporting/detail/suppliers`,
    procurementAnalytics: (slug: string) => `/t/${slug}/reporting/detail/procurement`,
    inventoryAnalytics: (slug: string) => `/t/${slug}/reporting/detail/inventory`,
    activity: (slug: string) => `/t/${slug}/reporting/activity`,
    exports: (slug: string) => `/t/${slug}/reporting/exports`,
    savedReports: (slug: string) => `/t/${slug}/reporting/saved-reports`,
    savedReportDetail: (slug: string, savedReportId: string) => `/t/${slug}/reporting/saved-reports/${savedReportId}`,
} as const;