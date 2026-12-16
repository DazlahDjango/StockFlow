// frontend/src/store/reporting/selectors/savedReport.selectors.ts

import type { RootState } from "@/store/types";

export const selectSavedReports = (state: RootState) => state.reporting.savedReports.list;

export const selectSavedReportsCount = (state: RootState) => state.reporting.savedReports.list.length;

export const selectSavedReportsLoading = (state: RootState) => state.reporting.savedReports.listLoading;

export const selectSavedReportsError = (state: RootState) => state.reporting.savedReports.listError;

export const selectSavedReportsIsEmpty = (state: RootState): boolean => {
    const s = state.reporting.savedReports;
    return s.list.length === 0 && !s.listLoading;
};

export const selectCurrentSavedReport = (state: RootState) => state.reporting.savedReports.current;

export const selectCurrentSavedReportLoading = (state: RootState) => state.reporting.savedReports.currentLoading;

export const selectCurrentSavedReportError = (state: RootState) => state.reporting.savedReports.currentError;

export const selectSavedReportCreateLoading = (state: RootState) => state.reporting.savedReports.createLoading;

export const selectSavedReportCreateError = (state: RootState) => state.reporting.savedReports.createError;

export const selectSavedReportUpdateLoading = (state: RootState) => state.reporting.savedReports.updateLoading;

export const selectSavedReportUpdateError = (state: RootState) => state.reporting.savedReports.updateError;

export const selectSavedReportDeleteLoading = (state: RootState) => state.reporting.savedReports.deleteLoading;

export const selectSavedReportDeleteError = (state: RootState) => state.reporting.savedReports.deleteError;

export const selectSavedReportShareLoading = (state: RootState) => state.reporting.savedReports.shareLoading;

export const selectSavedReportShareError = (state: RootState) => state.reporting.savedReports.shareError;

export const selectSavedReportRunLoading = (state: RootState) => state.reporting.savedReports.runLoading;

export const selectSavedReportRunError = (state: RootState) => state.reporting.savedReports.runError;

export const selectSavedReportLastRunResult = (state: RootState) => state.reporting.savedReports.lastRunResult;

export const selectSavedReportVisibilityFilter = (state: RootState) => state.reporting.savedReports.visibilityFilter;

export const selectSavedReportCategoryFilter = (state: RootState) => state.reporting.savedReports.categoryFilter;

export const selectSavedReportKeyFilter = (state: RootState) => state.reporting.savedReports.reportKeyFilter;

export const selectSavedReportById = (id: number) => (state: RootState) => state.reporting.savedReports.list.find((item) => item.id === id) ?? null;

export const selectDefaultSavedReports = (state: RootState) => state.reporting.savedReports.list.filter((item) => item.is_default);

export const selectSharedSavedReports = (state: RootState) => state.reporting.savedReports.list.filter((item) => item.visibility !== "private");

export const selectSavedReportsByReportKey = (reportKey: string) => (state: RootState) => state.reporting.savedReports.list.filter((item) => item.report_key === reportKey);

export const selectSavedReportsByCategory = (category: string) => (state: RootState) => state.reporting.savedReports.list.filter((item) => item.category === category);

export const selectSavedReportsByVisibility = (visibility: string) => (state: RootState) => state.reporting.savedReports.list.filter((item) => item.visibility === visibility);

export const selectSavedReportHasAnyError = (state: RootState): boolean => {
    const s = state.reporting.savedReports;
    return Boolean(s.listError || s.currentError || s.createError || s.updateError || s.deleteError || s.shareError || s.runError);
};