// frontend/src/store/reporting/selectors/export.selectors.ts

import type { RootState } from "@/store/types";

export const selectExportJobs = (state: RootState) => state.reporting.exports.list;

export const selectExportJobsCount = (state: RootState) => state.reporting.exports.list.length;

export const selectExportJobsLoading = (state: RootState) => state.reporting.exports.listLoading;

export const selectExportJobsError = (state: RootState) => state.reporting.exports.listError;

export const selectExportJobsIsEmpty = (state: RootState): boolean => {
    const e = state.reporting.exports;
    return e.list.length === 0 && !e.listLoading;
};

export const selectCurrentExportJob = (state: RootState) => state.reporting.exports.current;

export const selectCurrentExportJobLoading = (state: RootState) => state.reporting.exports.currentLoading;

export const selectCurrentExportJobError = (state: RootState) => state.reporting.exports.currentError;

export const selectExportJobStatus = (state: RootState) => state.reporting.exports.status;

export const selectExportJobStatusLoading = (state: RootState) => state.reporting.exports.statusLoading;

export const selectExportCreateLoading = (state: RootState) => state.reporting.exports.createLoading;

export const selectExportCreateError = (state: RootState) => state.reporting.exports.createError;

export const selectExportCancelLoading = (state: RootState) => state.reporting.exports.cancelLoading;

export const selectExportCancelError = (state: RootState) => state.reporting.exports.cancelError;

export const selectExportDeleteLoading = (state: RootState) => state.reporting.exports.deleteLoading;

export const selectExportDeleteError = (state: RootState) => state.reporting.exports.deleteError;

export const selectExportDownloadLoading = (state: RootState) => state.reporting.exports.downloadLoading;

export const selectExportDownloadError = (state: RootState) => state.reporting.exports.downloadError;

export const selectExportPolledJobId = (state: RootState) => state.reporting.exports.polledJobId;

export const selectExportPollingActive = (state: RootState) => state.reporting.exports.pollingActive;

export const selectExportJobById = (id: number) => (state: RootState) => state.reporting.exports.list.find((job) => job.id === id) ?? null;

export const selectExportJobsByStatus = (status: string) => (state: RootState) => state.reporting.exports.list.filter((job) => job.status === status);

export const selectExportJobsByReportKey = (reportKey: string) => (state: RootState) => state.reporting.exports.list.filter((job) => job.report_key === reportKey);

export const selectExportHasAnyError = (state: RootState): boolean => {
    const e = state.reporting.exports;
    return Boolean(e.listError || e.currentError || e.createError || e.cancelError || e.deleteError || e.downloadError);
};