// frontend/src/routes/reporting.routes.tsx

import { lazy } from "react";
import type { RouteObject } from "react-router-dom";
import { REPORTING_ROUTES } from "@/constants/routes/reporting";

const DashboardPage = lazy(() => import("@/pages/reporting/DashboardPage"));
const ReportsPage = lazy(() => import("@/pages/reporting/ReportsPage"));
const ReportDetailPage = lazy(() => import("@/pages/reporting/ReportDetailPage"));
const MovementsPage = lazy(() => import("@/pages/reporting/MovementsPage"));
const SalesAnalyticsPage = lazy(() => import("@/pages/reporting/SalesAnalyticsPage"));
const SupplierAnalyticsPage = lazy(() => import("@/pages/reporting/SupplierAnalyticsPage"));
const ProcurementAnalyticsPage = lazy(() => import("@/pages/reporting/ProcurementAnalyticsPage"));
const InventoryAnalyticsPage = lazy(() => import("@/pages/reporting/InventoryAnalyticsPage"));
const ActivityFeedPage = lazy(() => import("@/pages/reporting/ActivityFeedPage"));
const ExportsPage = lazy(() => import("@/pages/reporting/ExportsPage"));
const SavedReportsPage = lazy(() => import("@/pages/reporting/SavedReportsPage"));
const SavedReportDetailPage = lazy(() => import("@/pages/reporting/SavedReportDetailPage"));

export const reportingRoutes: RouteObject[] = [
    {
        path: REPORTING_ROUTES.root,
        children: [
            { index: true, element: <DashboardPage /> },
            { path: REPORTING_ROUTES.dashboard, element: <DashboardPage /> },
            { path: REPORTING_ROUTES.reports, element: <ReportsPage /> },
            { path: REPORTING_ROUTES.reportDetail, element: <ReportDetailPage /> },
            { path: REPORTING_ROUTES.movements, element: <MovementsPage /> },
            { path: REPORTING_ROUTES.salesAnalytics, element: <SalesAnalyticsPage /> },
            { path: REPORTING_ROUTES.supplierAnalytics, element: <SupplierAnalyticsPage /> },
            { path: REPORTING_ROUTES.procurementAnalytics, element: <ProcurementAnalyticsPage /> },
            { path: REPORTING_ROUTES.inventoryAnalytics, element: <InventoryAnalyticsPage /> },
            { path: REPORTING_ROUTES.activity, element: <ActivityFeedPage /> },
            { path: REPORTING_ROUTES.exports, element: <ExportsPage /> },
            { path: REPORTING_ROUTES.savedReports, element: <SavedReportsPage /> },
            { path: REPORTING_ROUTES.savedReportDetail, element: <SavedReportDetailPage /> },
        ],
    },
];