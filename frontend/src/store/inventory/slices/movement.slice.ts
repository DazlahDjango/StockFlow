import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { movementService } from "@/services/inventory";
import type { MovementState, InventorySliceError } from "../types";
import type { StockMovementPayload } from "@/types/inventory";

const initialState: MovementState = {
    list: { items: [], page: 1, pageSize: 25, totalCount: 0, totalPages: 0, next: null, previous: null, loading: false, error: null },
    detail: { item: null, loading: false, error: null },
    history: { items: [], page: 1, pageSize: 100, totalCount: 0, totalPages: 0, next: null, previous: null, loading: false, error: null },
    explanation: { item: null, loading: false, error: null },
    mutation: { loading: false, error: null, lastCompletedAt: null },
};

const handleError = (error: unknown): InventorySliceError => {
    const err = error as any;
    return { code: err.code || "unknown", message: err.message || "An error occurred", status: err.status || 500, details: err.details || [] };
};

export const fetchMovements = createAsyncThunk("inventory/movements/fetchList", async ({ tenantSlug, filters }: { tenantSlug: string; filters?: Record<string, unknown> }, { rejectWithValue }) => {
    try { return await movementService.list(tenantSlug, filters); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const fetchMovementDetail = createAsyncThunk("inventory/movements/fetchDetail", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await movementService.detail(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const fetchMovementHistory = createAsyncThunk("inventory/movements/fetchHistory", async ({ tenantSlug, filters }: { tenantSlug: string; filters: { product: string, warehouse?: string, start?: string, end?: string } }, { rejectWithValue }) => {
    try { return await movementService.history(tenantSlug, filters); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const fetchBalanceExplanation = createAsyncThunk("inventory/movements/fetchExplanation", async ({ tenantSlug, filters }: { tenantSlug: string; filters: { product: string, warehouse: string } }, { rejectWithValue }) => {
    try { return await movementService.explanation(tenantSlug, filters); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const createMovement = createAsyncThunk("inventory/movements/create", async ({ tenantSlug, payload }: { tenantSlug: string; payload: StockMovementPayload }, { rejectWithValue }) => {
    try { return await movementService.create(tenantSlug, payload); } catch (error) { return rejectWithValue(handleError(error)); }
});

const movementSlice = createSlice({
    name: "inventory/movements",
    initialState,
    reducers: {
        resetMovementDetail(state) { state.detail = initialState.detail; },
        clearMovementError(state) { state.list.error = null; state.detail.error = null; state.history.error = null; state.explanation.error = null; state.mutation.error = null; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchMovements.pending, (state) => { state.list.loading = true; state.list.error = null; })
            .addCase(fetchMovements.fulfilled, (state, action) => {
                state.list.loading = false;
                state.list.items = action.payload.items;
                state.list.page = Number(action.payload.pagination.page || 1);
                state.list.pageSize = Number(action.payload.pagination.page_size || 25);
                state.list.totalCount = Number(action.payload.pagination.total_count || 0);
            })
            .addCase(fetchMovements.rejected, (state, action) => { state.list.loading = false; state.list.error = action.payload as InventorySliceError; })

            .addCase(fetchMovementDetail.pending, (state) => { state.detail.loading = true; state.detail.error = null; })
            .addCase(fetchMovementDetail.fulfilled, (state, action) => { state.detail.loading = false; state.detail.item = action.payload; })
            .addCase(fetchMovementDetail.rejected, (state, action) => { state.detail.loading = false; state.detail.error = action.payload as InventorySliceError; })

            .addCase(fetchMovementHistory.pending, (state) => { state.history.loading = true; state.history.error = null; })
            .addCase(fetchMovementHistory.fulfilled, (state, action) => { state.history.loading = false; state.history.items = action.payload; })
            .addCase(fetchMovementHistory.rejected, (state, action) => { state.history.loading = false; state.history.error = action.payload as InventorySliceError; })

            .addCase(fetchBalanceExplanation.pending, (state) => { state.explanation.loading = true; state.explanation.error = null; })
            .addCase(fetchBalanceExplanation.fulfilled, (state, action) => { state.explanation.loading = false; state.explanation.item = action.payload; })
            .addCase(fetchBalanceExplanation.rejected, (state, action) => { state.explanation.loading = false; state.explanation.error = action.payload as InventorySliceError; })

            .addCase(createMovement.pending, (state) => { state.mutation.loading = true; state.mutation.error = null; })
            .addCase(createMovement.fulfilled, (state, action) => { state.mutation.loading = false; state.mutation.lastCompletedAt = new Date().toISOString(); state.list.items.unshift(action.payload); })
            .addCase(createMovement.rejected, (state, action) => { state.mutation.loading = false; state.mutation.error = action.payload as InventorySliceError; });
    },
});

export const { resetMovementDetail, clearMovementError } = movementSlice.actions;
export const movementReducer = movementSlice.reducer;