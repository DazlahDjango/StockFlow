// frontend/src/store/reporting/selectors/execution.selectors.ts

import type { RootState } from "@/store/types";

export const selectExecutionResult = (state: RootState) => state.reporting.execution.result;

export const selectExecutionResultData = (state: RootState) => state.reporting.execution.result?.result ?? null;

export const selectExecutionReportKey = (state: RootState) => state.reporting.execution.lastReportKey;

export const selectExecutionMeta = (state: RootState) => state.reporting.execution.result?.meta ?? null;

export const selectExecutionLoading = (state: RootState) => state.reporting.execution.loading;

export const selectExecutionError = (state: RootState) => state.reporting.execution.error;

export const selectExecutionIsRunning = (key: string) => (state: RootState): boolean => Boolean(state.reporting.execution.runningKeys[key]);

export const selectExecutionRunningKeys = (state: RootState) => state.reporting.execution.runningKeys;

export const selectExecutionHasResult = (state: RootState): boolean => state.reporting.execution.result !== null;