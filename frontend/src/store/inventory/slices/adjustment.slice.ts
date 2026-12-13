import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { adjustmentService } from "@/services/inventory";
import type { AdjustmentState, InventorySliceError } from "../types";
import type { CreateAdjustmentPayload } from "@/types/inventory";

const initialState: AdjustmentState = {
    list: { items: [], page: 1, pageSize: 25, totalCount: 0, totalPages: 0, next: null, previous: null, loading: false, error: null },
    detail: { item: null, loading: false, error: null },
    mutation: { loading: false, error: null, lastCompletedAt: null },
};

const handleError = (error: unknown): InventorySliceError => {
    const err = error as any;
    return { code: err.code || "unknown", message: err.message || "An error occurred", status: err.status || 500, details: err.details || [] };
};

export const fetchAdjustments = createAsyncThunk("inventory/adjustments/fetchList", async ({ tenantSlug, filters }: { tenantSlug: string; filters?: Record<string, unknown> }, { rejectWithValue }) => {
    try { return await adjustmentService.list(tenantSlug, filters); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const fetchAdjustmentDetail = createAsyncThunk("inventory/adjustments/fetchDetail", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await adjustmentService.detail(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const createAdjustment = createAsyncThunk("inventory/adjustments/create", async ({ tenantSlug, payload }: { tenantSlug: string; payload: CreateAdjustmentPayload }, { rejectWithValue }) => {
    try { return await adjustmentService.create(tenantSlug, payload); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const approveAdjustment = createAsyncThunk("inventory/adjustments/approve", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await adjustmentService.approve(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const rejectAdjustment = createAsyncThunk("inventory/adjustments/reject", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await adjustmentService.reject(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const postAdjustment = createAsyncThunk("inventory/adjustments/post", async ({ tenantSlug, id, idempotencyKey }: { tenantSlug: string; id: string; idempotencyKey: string }, { rejectWithValue }) => {
    try { return await adjustmentService.post(tenantSlug, id, idempotencyKey); } catch (error) { return rejectWithValue(handleError(error)); }
});

const adjustmentSlice = createSlice({
    name: "inventory/adjustments",
    initialState,
    reducers: {
        clearAdjustmentError(state) { state.list.error = null; state.detail.error = null; state.mutation.error = null; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchAdjustments.pending, (state) => { state.list.loading = true; state.list.error = null; })
            .addCase(fetchAdjustments.fulfilled, (state, action) => { state.list.loading = false; state.list.items = action.payload.items; state.list.totalCount = Number(action.payload.pagination.total_count || 0); })
            .addCase(fetchAdjustments.rejected, (state, action) => { state.list.loading = false; state.list.error = action.payload as InventorySliceError; })

            .addCase(fetchAdjustmentDetail.pending, (state) => { state.detail.loading = true; state.detail.error = null; })
            .addCase(fetchAdjustmentDetail.fulfilled, (state, action) => { state.detail.loading = false; state.detail.item = action.payload; })
            .addCase(fetchAdjustmentDetail.rejected, (state, action) => { state.detail.loading = false; state.detail.error = action.payload as InventorySliceError; })

            .addCase(createAdjustment.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); state.list.items.unshift(action.payload); })
            .addCase(approveAdjustment.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); const idx = state.list.items.findIndex(i => i.id === action.payload.id); if (idx !== -1) state.list.items[idx] = action.payload; if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload; })
            .addCase(rejectAdjustment.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); const idx = state.list.items.findIndex(i => i.id === action.payload.id); if (idx !== -1) state.list.items[idx] = action.payload; if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload; })
            .addCase(postAdjustment.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); const idx = state.list.items.findIndex(i => i.id === action.payload.id); if (idx !== -1) state.list.items[idx] = action.payload; if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload; });
    },
});

export const { clearAdjustmentError } = adjustmentSlice.actions;
export const adjustmentReducer = adjustmentSlice.reducer;