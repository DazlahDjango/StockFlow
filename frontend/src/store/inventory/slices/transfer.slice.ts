import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { transferService } from "@/services/inventory";
import type { TransferState, InventorySliceError } from "../types";
import type { CreateTransferPayload } from "@/types/inventory";

const initialState: TransferState = {
    list: { items: [], page: 1, pageSize: 25, totalCount: 0, totalPages: 0, next: null, previous: null, loading: false, error: null },
    detail: { item: null, loading: false, error: null },
    mutation: { loading: false, error: null, lastCompletedAt: null },
};

const handleError = (error: unknown): InventorySliceError => {
    const err = error as any;
    return { code: err.code || "unknown", message: err.message || "An error occurred", status: err.status || 500, details: err.details || [] };
};

export const fetchTransfers = createAsyncThunk("inventory/transfers/fetchList", async ({ tenantSlug, filters }: { tenantSlug: string; filters?: Record<string, unknown> }, { rejectWithValue }) => {
    try { return await transferService.list(tenantSlug, filters); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const fetchTransferDetail = createAsyncThunk("inventory/transfers/fetchDetail", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await transferService.detail(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const createTransfer = createAsyncThunk("inventory/transfers/create", async ({ tenantSlug, payload, idempotencyKey }: { tenantSlug: string; payload: CreateTransferPayload; idempotencyKey: string }, { rejectWithValue }) => {
    try { return await transferService.create(tenantSlug, payload, idempotencyKey); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const approveTransfer = createAsyncThunk("inventory/transfers/approve", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await transferService.approve(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const completeTransfer = createAsyncThunk("inventory/transfers/complete", async ({ tenantSlug, id, idempotencyKey }: { tenantSlug: string; id: string; idempotencyKey: string }, { rejectWithValue }) => {
    try { return await transferService.complete(tenantSlug, id, idempotencyKey); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const cancelTransfer = createAsyncThunk("inventory/transfers/cancel", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await transferService.cancel(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

const transferSlice = createSlice({
    name: "inventory/transfers",
    initialState,
    reducers: {
        clearTransferError(state) { state.list.error = null; state.detail.error = null; state.mutation.error = null; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchTransfers.pending, (state) => { state.list.loading = true; state.list.error = null; })
            .addCase(fetchTransfers.fulfilled, (state, action) => { state.list.loading = false; state.list.items = action.payload.items; state.list.totalCount = Number(action.payload.pagination.total_count || 0); })
            .addCase(fetchTransfers.rejected, (state, action) => { state.list.loading = false; state.list.error = action.payload as InventorySliceError; })

            .addCase(fetchTransferDetail.pending, (state) => { state.detail.loading = true; state.detail.error = null; })
            .addCase(fetchTransferDetail.fulfilled, (state, action) => { state.detail.loading = false; state.detail.item = action.payload; })
            .addCase(fetchTransferDetail.rejected, (state, action) => { state.detail.loading = false; state.detail.error = action.payload as InventorySliceError; })

            .addCase(createTransfer.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); state.list.items.unshift(action.payload); })
            .addCase(approveTransfer.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); const idx = state.list.items.findIndex(i => i.id === action.payload.id); if (idx !== -1) state.list.items[idx] = action.payload; if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload; })
            .addCase(completeTransfer.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); const idx = state.list.items.findIndex(i => i.id === action.payload.id); if (idx !== -1) state.list.items[idx] = action.payload; if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload; })
            .addCase(cancelTransfer.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); const idx = state.list.items.findIndex(i => i.id === action.payload.id); if (idx !== -1) state.list.items[idx] = action.payload; if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload; });
    },
});

export const { clearTransferError } = transferSlice.actions;
export const transferReducer = transferSlice.reducer;