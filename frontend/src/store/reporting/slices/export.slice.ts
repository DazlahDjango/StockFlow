// frontend/src/store/reporting/slices/export.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import type { PayloadAction } from "@reduxjs/toolkit";
import { exportService } from "@/services/reporting";
import type { ExportJob, ExportJobCreateRequest, ExportJobStatus, ExportListParams } from "@/types/reporting";

export interface ExportState {
    list: ExportJob[];
    listLoading: boolean;
    listError: string | null;
    current: ExportJob | null;
    currentLoading: boolean;
    currentError: string | null;
    status: ExportJobStatus | null;
    statusLoading: boolean;
    createLoading: boolean;
    createError: string | null;
    cancelLoading: boolean;
    cancelError: string | null;
    deleteLoading: boolean;
    deleteError: string | null;
    downloadLoading: boolean;
    downloadError: string | null;
    polledJobId: number | null;
    pollingActive: boolean;
}

const initialState: ExportState = {
    list: [],
    listLoading: false,
    listError: null,
    current: null,
    currentLoading: false,
    currentError: null,
    status: null,
    statusLoading: false,
    createLoading: false,
    createError: null,
    cancelLoading: false,
    cancelError: null,
    deleteLoading: false,
    deleteError: null,
    downloadLoading: false,
    downloadError: null,
    polledJobId: null,
    pollingActive: false,
};

const toErrorMessage = (error: unknown): string => {
    if (error && typeof error === "object" && "message" in error) return String((error as { message?: string }).message ?? "Request failed.");
    return "Request failed.";
};

export const fetchExportJobs = createAsyncThunk(
    "reporting/exports/fetchList",
    async ({ slug, params }: { slug: string; params?: ExportListParams }, { rejectWithValue }) => {
        try { return await exportService.list(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const createExportJob = createAsyncThunk(
    "reporting/exports/create",
    async ({ slug, payload }: { slug: string; payload: ExportJobCreateRequest }, { rejectWithValue }) => {
        try { return await exportService.create(slug, payload); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchExportJob = createAsyncThunk(
    "reporting/exports/fetchDetail",
    async ({ slug, jobId }: { slug: string; jobId: number | string }, { rejectWithValue }) => {
        try { return await exportService.detail(slug, jobId); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchExportJobStatus = createAsyncThunk(
    "reporting/exports/fetchStatus",
    async ({ slug, jobId }: { slug: string; jobId: number | string }, { rejectWithValue }) => {
        try { return await exportService.status(slug, jobId); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const cancelExportJob = createAsyncThunk(
    "reporting/exports/cancel",
    async ({ slug, jobId }: { slug: string; jobId: number | string }, { rejectWithValue }) => {
        try { return await exportService.cancel(slug, jobId); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const deleteExportJob = createAsyncThunk(
    "reporting/exports/delete",
    async ({ slug, jobId }: { slug: string; jobId: number | string }, { rejectWithValue }) => {
        try { await exportService.remove(slug, jobId); return { jobId }; }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const downloadExportJob = createAsyncThunk(
    "reporting/exports/download",
    async ({ slug, jobId, fallbackFileName }: { slug: string; jobId: number | string; fallbackFileName: string }, { rejectWithValue }) => {
        try { return await exportService.download(slug, jobId, fallbackFileName); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

const exportSlice = createSlice({
    name: "reporting/exports",
    initialState,
    reducers: {
        clearExportErrors(state) {
            state.listError = null;
            state.currentError = null;
            state.createError = null;
            state.cancelError = null;
            state.deleteError = null;
            state.downloadError = null;
        },
        setPollingActive(state, action: PayloadAction<boolean>) { state.pollingActive = action.payload; },
        setPolledJobId(state, action: PayloadAction<number | null>) { state.polledJobId = action.payload; },
        resetExports() { return initialState; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchExportJobs.pending, (state) => { state.listLoading = true; state.listError = null; })
            .addCase(fetchExportJobs.fulfilled, (state, action) => { state.listLoading = false; state.list = action.payload; })
            .addCase(fetchExportJobs.rejected, (state, action) => { state.listLoading = false; state.listError = (action.payload as string) ?? "Failed."; })
            .addCase(createExportJob.pending, (state) => { state.createLoading = true; state.createError = null; })
            .addCase(createExportJob.fulfilled, (state, action) => {
                state.createLoading = false;
                state.current = action.payload;
                state.list = [action.payload, ...state.list];
            })
            .addCase(createExportJob.rejected, (state, action) => { state.createLoading = false; state.createError = (action.payload as string) ?? "Failed."; })
            .addCase(fetchExportJob.pending, (state) => { state.currentLoading = true; state.currentError = null; })
            .addCase(fetchExportJob.fulfilled, (state, action) => {
                state.currentLoading = false;
                state.current = action.payload;
                state.list = state.list.map((job) => (job.id === action.payload.id ? action.payload : job));
            })
            .addCase(fetchExportJob.rejected, (state, action) => { state.currentLoading = false; state.currentError = (action.payload as string) ?? "Failed."; })
            .addCase(fetchExportJobStatus.pending, (state) => { state.statusLoading = true; })
            .addCase(fetchExportJobStatus.fulfilled, (state, action) => {
                state.statusLoading = false;
                state.status = action.payload;
                state.polledJobId = Number(action.payload.job_id);
                const existing = state.list.find((job) => job.id === Number(action.payload.job_id));
                if (existing) existing.status = action.payload.status;
                if (state.current && state.current.id === Number(action.payload.job_id)) state.current.status = action.payload.status;
            })
            .addCase(fetchExportJobStatus.rejected, (state) => { state.statusLoading = false; })
            .addCase(cancelExportJob.pending, (state) => { state.cancelLoading = true; state.cancelError = null; })
            .addCase(cancelExportJob.fulfilled, (state, action) => {
                state.cancelLoading = false;
                state.current = action.payload;
                state.list = state.list.map((job) => (job.id === action.payload.id ? action.payload : job));
            })
            .addCase(cancelExportJob.rejected, (state, action) => { state.cancelLoading = false; state.cancelError = (action.payload as string) ?? "Failed."; })
            .addCase(deleteExportJob.pending, (state) => { state.deleteLoading = true; state.deleteError = null; })
            .addCase(deleteExportJob.fulfilled, (state, action) => {
                state.deleteLoading = false;
                const jobId = Number(action.payload.jobId);
                state.list = state.list.filter((job) => job.id !== jobId);
                if (state.current && state.current.id === jobId) state.current = null;
            })
            .addCase(deleteExportJob.rejected, (state, action) => { state.deleteLoading = false; state.deleteError = (action.payload as string) ?? "Failed."; })
            .addCase(downloadExportJob.pending, (state) => { state.downloadLoading = true; state.downloadError = null; })
            .addCase(downloadExportJob.fulfilled, (state) => { state.downloadLoading = false; })
            .addCase(downloadExportJob.rejected, (state, action) => { state.downloadLoading = false; state.downloadError = (action.payload as string) ?? "Failed."; });
    },
});

export const { clearExportErrors, setPollingActive, setPolledJobId, resetExports } = exportSlice.actions;
export const exportReducer = exportSlice.reducer;
export const exportActions = exportSlice.actions;
export default exportSlice.reducer;