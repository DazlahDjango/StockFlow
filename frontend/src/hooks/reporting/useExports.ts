// frontend/src/hooks/reporting/useExports.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    cancelExportJob,
    clearExportErrors,
    createExportJob,
    deleteExportJob,
    downloadExportJob,
    fetchExportJob,
    fetchExportJobs,
    fetchExportJobStatus,
    resetExports,
    selectCurrentExportJob,
    selectCurrentExportJobError,
    selectCurrentExportJobLoading,
    selectExportCancelError,
    selectExportCancelLoading,
    selectExportCreateError,
    selectExportCreateLoading,
    selectExportDeleteError,
    selectExportDeleteLoading,
    selectExportDownloadError,
    selectExportDownloadLoading,
    selectExportHasAnyError,
    selectExportJobStatus,
    selectExportJobs,
    selectExportJobsError,
    selectExportJobsIsEmpty,
    selectExportJobsLoading,
    selectExportPollingActive,
} from "@/store/reporting";
import type { ExportJobCreateRequest, ExportListParams } from "@/types/reporting";

export interface UseExportsOptions {
    slug: string;
    autoLoad?: boolean;
}

export interface UseExportsResult {
    jobs: ReturnType<typeof selectExportJobs>;
    jobsLoading: boolean;
    jobsError: string | null;
    jobsEmpty: boolean;
    current: ReturnType<typeof selectCurrentExportJob>;
    currentLoading: boolean;
    currentError: string | null;
    status: ReturnType<typeof selectExportJobStatus>;
    createLoading: boolean;
    createError: string | null;
    cancelLoading: boolean;
    cancelError: string | null;
    deleteLoading: boolean;
    deleteError: string | null;
    downloadLoading: boolean;
    downloadError: string | null;
    pollingActive: boolean;
    hasError: boolean;
    loadJobs: (params?: ExportListParams) => Promise<void>;
    loadJob: (jobId: number | string) => Promise<void>;
    pollStatus: (jobId: number | string) => Promise<void>;
    create: (payload: ExportJobCreateRequest) => Promise<ReturnType<typeof createExportJob.fulfilled>["payload"]>;
    cancel: (jobId: number | string) => Promise<void>;
    remove: (jobId: number | string) => Promise<void>;
    download: (jobId: number | string, fallbackFileName: string) => Promise<void>;
    clearErrors: () => void;
    reset: () => void;
}

export const useExports = (options: UseExportsOptions): UseExportsResult => {
    const { slug, autoLoad = false } = options;
    const dispatch = useAppDispatch();
    const jobs = useAppSelector(selectExportJobs);
    const jobsLoading = useAppSelector(selectExportJobsLoading);
    const jobsError = useAppSelector(selectExportJobsError);
    const jobsEmpty = useAppSelector(selectExportJobsIsEmpty);
    const current = useAppSelector(selectCurrentExportJob);
    const currentLoading = useAppSelector(selectCurrentExportJobLoading);
    const currentError = useAppSelector(selectCurrentExportJobError);
    const status = useAppSelector(selectExportJobStatus);
    const createLoading = useAppSelector(selectExportCreateLoading);
    const createError = useAppSelector(selectExportCreateError);
    const cancelLoading = useAppSelector(selectExportCancelLoading);
    const cancelError = useAppSelector(selectExportCancelError);
    const deleteLoading = useAppSelector(selectExportDeleteLoading);
    const deleteError = useAppSelector(selectExportDeleteError);
    const downloadLoading = useAppSelector(selectExportDownloadLoading);
    const downloadError = useAppSelector(selectExportDownloadError);
    const pollingActive = useAppSelector(selectExportPollingActive);
    const hasError = useAppSelector(selectExportHasAnyError);

    const loadJobs = useCallback(
        async (params?: ExportListParams) => {
            await dispatch(fetchExportJobs({ slug, params }));
        },
        [dispatch, slug]
    );

    const loadJob = useCallback(
        async (jobId: number | string) => {
            await dispatch(fetchExportJob({ slug, jobId }));
        },
        [dispatch, slug]
    );

    const pollStatus = useCallback(
        async (jobId: number | string) => {
            await dispatch(fetchExportJobStatus({ slug, jobId }));
        },
        [dispatch, slug]
    );

    const create = useCallback(
        async (payload: ExportJobCreateRequest) => {
            const action = await dispatch(createExportJob({ slug, payload }));
            if (createExportJob.fulfilled.match(action)) return action.payload;
            throw new Error(typeof action.payload === "string" ? action.payload : "Failed to create export.");
        },
        [dispatch, slug]
    );

    const cancel = useCallback(
        async (jobId: number | string) => {
            await dispatch(cancelExportJob({ slug, jobId }));
        },
        [dispatch, slug]
    );

    const remove = useCallback(
        async (jobId: number | string) => {
            await dispatch(deleteExportJob({ slug, jobId }));
        },
        [dispatch, slug]
    );

    const download = useCallback(
        async (jobId: number | string, fallbackFileName: string) => {
            const action = await dispatch(downloadExportJob({ slug, jobId, fallbackFileName }));
            if (downloadExportJob.fulfilled.match(action)) {
                const { blob, file_name } = action.payload;
                const url = URL.createObjectURL(blob);
                const link = document.createElement("a");
                link.href = url;
                link.download = file_name;
                document.body.appendChild(link);
                link.click();
                link.remove();
                URL.revokeObjectURL(url);
            }
        },
        [dispatch, slug]
    );

    const clearErrors = useCallback(() => dispatch(clearExportErrors()), [dispatch]);
    const reset = useCallback(() => dispatch(resetExports()), [dispatch]);

    return useMemo(
        () => ({
            jobs, jobsLoading, jobsError, jobsEmpty,
            current, currentLoading, currentError, status,
            createLoading, createError, cancelLoading, cancelError,
            deleteLoading, deleteError, downloadLoading, downloadError,
            pollingActive, hasError,
            loadJobs, loadJob, pollStatus, create, cancel, remove, download,
            clearErrors, reset,
        }),
        [jobs, jobsLoading, jobsError, jobsEmpty, current, currentLoading, currentError, status, createLoading, createError, cancelLoading, cancelError, deleteLoading, deleteError, downloadLoading, downloadError, pollingActive, hasError, loadJobs, loadJob, pollStatus, create, cancel, remove, download, clearErrors, reset]
    );
};