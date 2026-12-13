import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { countService } from "@/services/inventory";
import type { CountState, InventorySliceError } from "../types";
import type { CreateCountPayload, SubmitCountPayload } from "@/types/inventory";

const initialState: CountState = {
    list: { items: [], page: 1, pageSize: 25, totalCount: 0, totalPages: 0, next: null, previous: null, loading: false, error: null },
    detail: { item: null, loading: false, error: null },
    variance: { item: null, loading: false, error: null },
    mutation: { loading: false, error: null, lastCompletedAt: null },
};

const handleError = (error: unknown): InventorySliceError => {
    const err = error as any;
    return { code: err.code || "unknown", message: err.message || "An error occurred", status: err.status || 500, details: err.details || [] };
};

export const fetchCounts = createAsyncThunk("inventory/counts/fetchList", async ({ tenantSlug, filters }: { tenantSlug: string; filters?: Record<string, unknown> }, { rejectWithValue }) => {
    try { return await countService.list(tenantSlug, filters); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const fetchCountDetail = createAsyncThunk("inventory/counts/fetchDetail", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await countService.detail(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const createCount = createAsyncThunk("inventory/counts/create", async ({ tenantSlug, payload }: { tenantSlug: string; payload: CreateCountPayload }, { rejectWithValue }) => {
    try { return await countService.create(tenantSlug, payload); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const submitCount = createAsyncThunk("inventory/counts/submit", async ({ tenantSlug, id, payload }: { tenantSlug: string; id: string; payload: SubmitCountPayload }, { rejectWithValue }) => {
    try { return await countService.submit(tenantSlug, id, payload); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const reviewCount = createAsyncThunk("inventory/counts/review", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await countService.review(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const postCount = createAsyncThunk("inventory/counts/post", async ({ tenantSlug, id, idempotencyKey, payload }: { tenantSlug: string; id: string; idempotencyKey: string; payload?: { reason?: string, note?: string } }, { rejectWithValue }) => {
    try { return await countService.post(tenantSlug, id, idempotencyKey, payload); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const cancelCount = createAsyncThunk("inventory/counts/cancel", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await countService.cancel(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const fetchCountVariance = createAsyncThunk("inventory/counts/variance", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await countService.variance(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

const countSlice = createSlice({
    name: "inventory/counts",
    initialState,
    reducers: {
        clearCountError(state) { state.list.error = null; state.detail.error = null; state.variance.error = null; state.mutation.error = null; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchCounts.pending, (state) => { state.list.loading = true; state.list.error = null; })
            .addCase(fetchCounts.fulfilled, (state, action) => { state.list.loading = false; state.list.items = action.payload.items; state.list.totalCount = Number(action.payload.pagination.total_count || 0); })
            .addCase(fetchCounts.rejected, (state, action) => { state.list.loading = false; state.list.error = action.payload as InventorySliceError; })

            .addCase(fetchCountDetail.pending, (state) => { state.detail.loading = true; state.detail.error = null; })
            .addCase(fetchCountDetail.fulfilled, (state, action) => { state.detail.loading = false; state.detail.item = action.payload; })
            .addCase(fetchCountDetail.rejected, (state, action) => { state.detail.loading = false; state.detail.error = action.payload as InventorySliceError; })

            .addCase(fetchCountVariance.pending, (state) => { state.variance.loading = true; state.variance.error = null; })
            .addCase(fetchCountVariance.fulfilled, (state, action) => { state.variance.loading = false; state.variance.item = action.payload; })
            .addCase(fetchCountVariance.rejected, (state, action) => { state.variance.loading = false; state.variance.error = action.payload as InventorySliceError; })

            .addCase(createCount.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); state.list.items.unshift(action.payload); })
            .addCase(submitCount.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); const idx = state.list.items.findIndex(i => i.id === action.payload.id); if (idx !== -1) state.list.items[idx] = action.payload; if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload; })
            .addCase(reviewCount.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); const idx = state.list.items.findIndex(i => i.id === action.payload.id); if (idx !== -1) state.list.items[idx] = action.payload; if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload; })
            .addCase(postCount.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); const idx = state.list.items.findIndex(i => i.id === action.payload.id); if (idx !== -1) state.list.items[idx] = action.payload; if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload; })
            .addCase(cancelCount.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); const idx = state.list.items.findIndex(i => i.id === action.payload.id); if (idx !== -1) state.list.items[idx] = action.payload; if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload; });
    },
});

export const { clearCountError } = countSlice.actions;
export const countReducer = countSlice.reducer;