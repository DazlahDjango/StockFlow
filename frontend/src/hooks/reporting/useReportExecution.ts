import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    clearExecutionError,
    resetExecution,
    runReport,
    selectExecutionError,
    selectExecutionLoading,
    selectExecutionMeta,
    selectExecutionReportKey,
    selectExecutionResult,
    selectExecutionResultData,
    selectExecutionRunningKeys,
} from "@/store/reporting";
import type { ReportMeta, ReportRunRequest, ReportRunResponse } from "@/types/reporting";

export interface UseReportExecutionOptions {
    slug: string;
    reportKey?: string;
}

export interface UseReportExecutionResult {
    result: ReportRunResponse<unknown> | null;
    resultData: unknown;
    meta: ReportMeta | null;
    lastReportKey: string | null;
    loading: boolean;
    error: string | null;
    isRunning: (key?: string) => boolean;
    run: (payload: ReportRunRequest) => Promise<ReportRunResponse<unknown>>;
    runCurrent: (params?: Record<string, unknown>, includeMeta?: boolean) => Promise<ReportRunResponse<unknown>>;
    clearError: () => void;
    reset: () => void;
}

export const useReportExecution = (options: UseReportExecutionOptions): UseReportExecutionResult => {
    const { slug, reportKey } = options;
    const dispatch = useAppDispatch();
    const result = useAppSelector(selectExecutionResult);
    const resultData = useAppSelector(selectExecutionResultData);
    const meta = useAppSelector(selectExecutionMeta);
    const lastReportKey = useAppSelector(selectExecutionReportKey);
    const loading = useAppSelector(selectExecutionLoading);
    const error = useAppSelector(selectExecutionError);
    const runningKeys = useAppSelector(selectExecutionRunningKeys);

    const isRunning = useCallback(
        (key?: string) => {
            const k = key ?? reportKey ?? "";
            if (!k) return loading;
            return Boolean(runningKeys[k]);
        },
        [runningKeys, loading, reportKey]
    );

    const run = useCallback(
        async (payload: ReportRunRequest): Promise<ReportRunResponse<unknown>> => {
            const action = await dispatch(runReport({ slug, payload }));
            if (runReport.fulfilled.match(action)) {
                return action.payload as ReportRunResponse<unknown>;
            }
            throw new Error(typeof action.payload === "string" ? action.payload : "Failed to run report.");
        },
        [dispatch, slug]
    );

    const runCurrent = useCallback(
        async (params?: Record<string, unknown>, includeMeta = false): Promise<ReportRunResponse<unknown>> => {
            if (!reportKey) throw new Error("reportKey is required.");
            return run({ report_key: reportKey, params: params ?? {}, include_meta: includeMeta });
        },
        [run, reportKey]
    );

    const clearError = useCallback(() => dispatch(clearExecutionError()), [dispatch]);
    const reset = useCallback(() => dispatch(resetExecution()), [dispatch]);

    return { result, resultData, meta, lastReportKey, loading, error, isRunning, run, runCurrent, clearError, reset };
};