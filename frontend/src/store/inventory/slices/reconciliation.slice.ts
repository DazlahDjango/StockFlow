import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { reconciliationService } from "@/services/inventory";
import type { ReconciliationState, InventorySliceError } from "../types";

const initialState: ReconciliationState = {
    report: { item: null, loading: false, error: null },
};

const handleError = (error: unknown): InventorySliceError => {
    const err = error as any;
    return { code: err.code || "unknown", message: err.message || "An error occurred", status: err.status || 500, details: err.details || [] };
};

export const runReconciliation = createAsyncThunk("inventory/reconciliation/run", async ({ tenantSlug }: { tenantSlug: string }, { rejectWithValue }) => {
    try { return await reconciliationService.run(tenantSlug); } catch (error) { return rejectWithValue(handleError(error)); }
});

const reconciliationSlice = createSlice({
    name: "inventory/reconciliation",
    initialState,
    reducers: {
        clearReconciliationError(state) { state.report.error = null; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(runReconciliation.pending, (state) => { state.report.loading = true; state.report.error = null; })
            .addCase(runReconciliation.fulfilled, (state, action) => { state.report.loading = false; state.report.item = action.payload; })
            .addCase(runReconciliation.rejected, (state, action) => { state.report.loading = false; state.report.error = action.payload as InventorySliceError; });
    },
});

export const { clearReconciliationError } = reconciliationSlice.actions;
export const reconciliationReducer = reconciliationSlice.reducer;