// frontend/src/store/reporting/slices/execution.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { executionService } from "@/services/reporting";
import type { ReportRunRequest, ReportRunResponse } from "@/types/reporting";

export interface ExecutionState {
    lastReportKey: string | null;
    result: ReportRunResponse<unknown> | null;
    loading: boolean;
    error: string | null;
    runningKeys: Record<string, boolean>;
}

const initialState: ExecutionState = {
    lastReportKey: null,
    result: null,
    loading: false,
    error: null,
    runningKeys: {},
};

const toErrorMessage = (error: unknown): string => {
    if (error && typeof error === "object" && "message" in error) return String((error as { message?: string }).message ?? "Request failed.");
    return "Request failed.";
};

export const runReport = createAsyncThunk(
    "reporting/execution/run",
    async ({ slug, payload }: { slug: string; payload: ReportRunRequest }, { rejectWithValue }) => {
        try { return await executionService.run(slug, payload); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

const executionSlice = createSlice({
    name: "reporting/execution",
    initialState,
    reducers: {
        clearExecutionError(state) { state.error = null; },
        resetExecution() { return initialState; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(runReport.pending, (state, action) => {
                const key = action.meta.arg.payload.report_key;
                state.loading = true;
                state.error = null;
                state.runningKeys[key] = true;
            })
            .addCase(runReport.fulfilled, (state, action) => {
                const key = action.meta.arg.payload.report_key;
                state.loading = false;
                state.result = action.payload as ReportRunResponse<unknown>;
                state.lastReportKey = key;
                delete state.runningKeys[key];
            })
            .addCase(runReport.rejected, (state, action) => {
                const key = action.meta.arg.payload.report_key;
                state.loading = false;
                state.error = (action.payload as string) ?? "Failed to run report.";
                delete state.runningKeys[key];
            });
    },
});

export const { clearExecutionError, resetExecution } = executionSlice.actions;
export const executionReducer = executionSlice.reducer;
export const executionActions = executionSlice.actions;
export default executionSlice.reducer;