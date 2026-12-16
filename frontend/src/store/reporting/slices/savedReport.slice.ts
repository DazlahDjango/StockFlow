// frontend/src/store/reporting/slices/savedReport.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import type { PayloadAction } from "@reduxjs/toolkit";
import { savedReportService } from "@/services/reporting";
import type {
    SavedReport,
    SavedReportCreateRequest,
    SavedReportListParams,
    SavedReportShareRequest,
    SavedReportUpdateRequest,
} from "@/types/reporting";
import type { SavedReportVisibility } from "@/constants/api/reporting";

export interface SavedReportState {
    list: SavedReport[];
    listLoading: boolean;
    listError: string | null;
    current: SavedReport | null;
    currentLoading: boolean;
    currentError: string | null;
    createLoading: boolean;
    createError: string | null;
    updateLoading: boolean;
    updateError: string | null;
    deleteLoading: boolean;
    deleteError: string | null;
    shareLoading: boolean;
    shareError: string | null;
    runLoading: boolean;
    runError: string | null;
    lastRunResult: unknown | null;
    visibilityFilter: SavedReportVisibility | null;
    categoryFilter: string | null;
    reportKeyFilter: string | null;
}

const initialState: SavedReportState = {
    list: [],
    listLoading: false,
    listError: null,
    current: null,
    currentLoading: false,
    currentError: null,
    createLoading: false,
    createError: null,
    updateLoading: false,
    updateError: null,
    deleteLoading: false,
    deleteError: null,
    shareLoading: false,
    shareError: null,
    runLoading: false,
    runError: null,
    lastRunResult: null,
    visibilityFilter: null,
    categoryFilter: null,
    reportKeyFilter: null,
};

const toErrorMessage = (error: unknown): string => {
    if (error && typeof error === "object" && "message" in error) return String((error as { message?: string }).message ?? "Request failed.");
    return "Request failed.";
};

export const fetchSavedReports = createAsyncThunk(
    "reporting/savedReports/fetchList",
    async ({ slug, params }: { slug: string; params?: SavedReportListParams }, { rejectWithValue }) => {
        try { return await savedReportService.list(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const createSavedReport = createAsyncThunk(
    "reporting/savedReports/create",
    async ({ slug, payload }: { slug: string; payload: SavedReportCreateRequest }, { rejectWithValue }) => {
        try { return await savedReportService.create(slug, payload); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchSavedReport = createAsyncThunk(
    "reporting/savedReports/fetchDetail",
    async ({ slug, savedReportId }: { slug: string; savedReportId: number | string }, { rejectWithValue }) => {
        try { return await savedReportService.detail(slug, savedReportId); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const updateSavedReport = createAsyncThunk(
    "reporting/savedReports/update",
    async ({ slug, savedReportId, payload }: { slug: string; savedReportId: number | string; payload: SavedReportUpdateRequest }, { rejectWithValue }) => {
        try { return await savedReportService.update(slug, savedReportId, payload); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const deleteSavedReport = createAsyncThunk(
    "reporting/savedReports/delete",
    async ({ slug, savedReportId }: { slug: string; savedReportId: number | string }, { rejectWithValue }) => {
        try { await savedReportService.remove(slug, savedReportId); return { savedReportId }; }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const shareSavedReport = createAsyncThunk(
    "reporting/savedReports/share",
    async ({ slug, savedReportId, payload }: { slug: string; savedReportId: number | string; payload: SavedReportShareRequest }, { rejectWithValue }) => {
        try { return await savedReportService.share(slug, savedReportId, payload); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const unshareSavedReport = createAsyncThunk(
    "reporting/savedReports/unshare",
    async ({ slug, savedReportId }: { slug: string; savedReportId: number | string }, { rejectWithValue }) => {
        try { return await savedReportService.unshare(slug, savedReportId); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const setDefaultSavedReport = createAsyncThunk(
    "reporting/savedReports/setDefault",
    async ({ slug, savedReportId }: { slug: string; savedReportId: number | string }, { rejectWithValue }) => {
        try { return await savedReportService.setDefault(slug, savedReportId); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const runSavedReport = createAsyncThunk(
    "reporting/savedReports/run",
    async ({ slug, savedReportId }: { slug: string; savedReportId: number | string }, { rejectWithValue }) => {
        try { return await savedReportService.run(slug, savedReportId); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

const savedReportSlice = createSlice({
    name: "reporting/savedReports",
    initialState,
    reducers: {
        clearSavedReportErrors(state) {
            state.listError = null;
            state.currentError = null;
            state.createError = null;
            state.updateError = null;
            state.deleteError = null;
            state.shareError = null;
            state.runError = null;
        },
        setVisibilityFilter(state, action: PayloadAction<SavedReportVisibility | null>) { state.visibilityFilter = action.payload; },
        setCategoryFilter(state, action: PayloadAction<string | null>) { state.categoryFilter = action.payload; },
        setReportKeyFilter(state, action: PayloadAction<string | null>) { state.reportKeyFilter = action.payload; },
        resetSavedReports() { return initialState; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchSavedReports.pending, (state) => { state.listLoading = true; state.listError = null; })
            .addCase(fetchSavedReports.fulfilled, (state, action) => { state.listLoading = false; state.list = action.payload; })
            .addCase(fetchSavedReports.rejected, (state, action) => { state.listLoading = false; state.listError = (action.payload as string) ?? "Failed."; })
            .addCase(createSavedReport.pending, (state) => { state.createLoading = true; state.createError = null; })
            .addCase(createSavedReport.fulfilled, (state, action) => {
                state.createLoading = false;
                state.list = [action.payload, ...state.list];
                state.current = action.payload;
            })
            .addCase(createSavedReport.rejected, (state, action) => { state.createLoading = false; state.createError = (action.payload as string) ?? "Failed."; })
            .addCase(fetchSavedReport.pending, (state) => { state.currentLoading = true; state.currentError = null; })
            .addCase(fetchSavedReport.fulfilled, (state, action) => {
                state.currentLoading = false;
                state.current = action.payload;
                state.list = state.list.map((item) => (item.id === action.payload.id ? action.payload : item));
            })
            .addCase(fetchSavedReport.rejected, (state, action) => { state.currentLoading = false; state.currentError = (action.payload as string) ?? "Failed."; })
            .addCase(updateSavedReport.pending, (state) => { state.updateLoading = true; state.updateError = null; })
            .addCase(updateSavedReport.fulfilled, (state, action) => {
                state.updateLoading = false;
                state.current = action.payload;
                state.list = state.list.map((item) => (item.id === action.payload.id ? action.payload : item));
            })
            .addCase(updateSavedReport.rejected, (state, action) => { state.updateLoading = false; state.updateError = (action.payload as string) ?? "Failed."; })
            .addCase(deleteSavedReport.pending, (state) => { state.deleteLoading = true; state.deleteError = null; })
            .addCase(deleteSavedReport.fulfilled, (state, action) => {
                state.deleteLoading = false;
                const id = Number(action.payload.savedReportId);
                state.list = state.list.filter((item) => item.id !== id);
                if (state.current && state.current.id === id) state.current = null;
            })
            .addCase(deleteSavedReport.rejected, (state, action) => { state.deleteLoading = false; state.deleteError = (action.payload as string) ?? "Failed."; })
            .addCase(shareSavedReport.pending, (state) => { state.shareLoading = true; state.shareError = null; })
            .addCase(shareSavedReport.fulfilled, (state, action) => {
                state.shareLoading = false;
                state.current = action.payload;
                state.list = state.list.map((item) => (item.id === action.payload.id ? action.payload : item));
            })
            .addCase(shareSavedReport.rejected, (state, action) => { state.shareLoading = false; state.shareError = (action.payload as string) ?? "Failed."; })
            .addCase(unshareSavedReport.pending, (state) => { state.shareLoading = true; state.shareError = null; })
            .addCase(unshareSavedReport.fulfilled, (state, action) => {
                state.shareLoading = false;
                state.current = action.payload;
                state.list = state.list.map((item) => (item.id === action.payload.id ? action.payload : item));
            })
            .addCase(unshareSavedReport.rejected, (state, action) => { state.shareLoading = false; state.shareError = (action.payload as string) ?? "Failed."; })
            .addCase(setDefaultSavedReport.pending, (state) => { state.updateLoading = true; state.updateError = null; })
            .addCase(setDefaultSavedReport.fulfilled, (state, action) => {
                state.updateLoading = false;
                state.list = state.list.map((item) => {
                    if (item.id === action.payload.id) return action.payload;
                    if (item.owner_id === action.payload.owner_id && item.report_key === action.payload.report_key) return { ...item, is_default: false };
                    return item;
                });
            })
            .addCase(setDefaultSavedReport.rejected, (state, action) => { state.updateLoading = false; state.updateError = (action.payload as string) ?? "Failed."; })
            .addCase(runSavedReport.pending, (state) => { state.runLoading = true; state.runError = null; })
            .addCase(runSavedReport.fulfilled, (state, action) => {
                state.runLoading = false;
                state.lastRunResult = (action.payload as { result: unknown }).result;
                if (state.current && state.current.id === action.meta.arg.savedReportId) {
                    state.current.run_count = state.current.run_count + 1;
                }
            })
            .addCase(runSavedReport.rejected, (state, action) => { state.runLoading = false; state.runError = (action.payload as string) ?? "Failed."; });
    },
});

export const { clearSavedReportErrors, setVisibilityFilter, setCategoryFilter, setReportKeyFilter, resetSavedReports } = savedReportSlice.actions;
export const savedReportReducer = savedReportSlice.reducer;
export const savedReportActions = savedReportSlice.actions;
export default savedReportSlice.reducer;