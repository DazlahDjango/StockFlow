// frontend/src/store/reporting/selectors/base.selectors.ts

import type { RootState } from "@/store/types";
import type { ReportingState } from "../types";

export type ReportingSliceKey = keyof ReportingState;

export const selectReportingState = (state: RootState): ReportingState => state.reporting;

export const selectReportingSlice = <K extends ReportingSliceKey>(key: K) => (state: RootState) => state.reporting[key];

export const selectDashboardState = (state: RootState) => state.reporting.dashboard;

export const selectDetailState = (state: RootState) => state.reporting.detail;

export const selectExecutionState = (state: RootState) => state.reporting.execution;

export const selectExportsState = (state: RootState) => state.reporting.exports;

export const selectSavedReportsState = (state: RootState) => state.reporting.savedReports;

export const selectHasAnyError = (state: RootState): boolean => {
    const r = state.reporting;
    return Boolean(
        r.dashboard.composite.error ||
        r.dashboard.kpi.error ||
        r.dashboard.inventoryOverview.error ||
        r.dashboard.stockByLocation.error ||
        r.dashboard.stockByCategory.error ||
        r.dashboard.lowStock.error ||
        r.dashboard.topMoving.error ||
        r.dashboard.purchaseOrderSummary.error ||
        r.dashboard.stockSummary.error ||
        r.dashboard.recentActivity.error ||
        r.dashboard.warehouseUtilization.error ||
        r.detail.movements.error ||
        r.detail.movementsSummary.error ||
        r.detail.salesSummary.error ||
        r.detail.salesPipeline.error ||
        r.detail.supplierSummary.error ||
        r.detail.supplierPerformance.error ||
        r.execution.error ||
        r.exports.listError ||
        r.exports.currentError ||
        r.exports.createError ||
        r.exports.cancelError ||
        r.exports.deleteError ||
        r.exports.downloadError ||
        r.savedReports.listError ||
        r.savedReports.currentError ||
        r.savedReports.createError ||
        r.savedReports.updateError ||
        r.savedReports.deleteError ||
        r.savedReports.shareError ||
        r.savedReports.runError
    );
};

export const selectAnyMutationLoading = (state: RootState): boolean => {
    const r = state.reporting;
    return Boolean(
        r.execution.loading ||
        r.exports.createLoading ||
        r.exports.cancelLoading ||
        r.exports.deleteLoading ||
        r.exports.downloadLoading ||
        r.savedReports.createLoading ||
        r.savedReports.updateLoading ||
        r.savedReports.deleteLoading ||
        r.savedReports.shareLoading ||
        r.savedReports.runLoading
    );
};