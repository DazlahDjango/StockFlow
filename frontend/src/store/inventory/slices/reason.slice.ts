import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { reasonService } from "@/services/inventory";
import type { ReasonState, InventorySliceError } from "../types";
import type { CreateStockMovementReasonPayload, UpdateStockMovementReasonPayload } from "@/types/inventory";

const initialState: ReasonState = {
    list: { items: [], page: 1, pageSize: 25, totalCount: 0, totalPages: 0, next: null, previous: null, loading: false, error: null },
    detail: { item: null, loading: false, error: null },
    mutation: { loading: false, error: null, lastCompletedAt: null },
};

const handleError = (error: unknown): InventorySliceError => {
    const err = error as any;
    return { code: err.code || "unknown", message: err.message || "An error occurred", status: err.status || 500, details: err.details || [] };
};

export const fetchReasons = createAsyncThunk("inventory/reasons/fetchList", async ({ tenantSlug, filters }: { tenantSlug: string; filters?: Record<string, unknown> }, { rejectWithValue }) => {
    try {
        return await reasonService.list(tenantSlug, filters);
    } catch (error) {
        return rejectWithValue(handleError(error));
    }
});

export const fetchReasonDetail = createAsyncThunk("inventory/reasons/fetchDetail", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try {
        return await reasonService.detail(tenantSlug, id);
    } catch (error) {
        return rejectWithValue(handleError(error));
    }
});

export const createReason = createAsyncThunk("inventory/reasons/create", async ({ tenantSlug, payload }: { tenantSlug: string; payload: CreateStockMovementReasonPayload }, { rejectWithValue }) => {
    try {
        return await reasonService.create(tenantSlug, payload);
    } catch (error) {
        return rejectWithValue(handleError(error));
    }
});

export const updateReason = createAsyncThunk("inventory/reasons/update", async ({ tenantSlug, id, payload }: { tenantSlug: string; id: string; payload: UpdateStockMovementReasonPayload }, { rejectWithValue }) => {
    try {
        return await reasonService.update(tenantSlug, id, payload);
    } catch (error) {
        return rejectWithValue(handleError(error));
    }
});

export const deleteReason = createAsyncThunk("inventory/reasons/delete", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try {
        await reasonService.destroy(tenantSlug, id);
        return id;
    } catch (error) {
        return rejectWithValue(handleError(error));
    }
});

export const activateReason = createAsyncThunk("inventory/reasons/activate", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try {
        return await reasonService.activate(tenantSlug, id);
    } catch (error) {
        return rejectWithValue(handleError(error));
    }
});

export const deactivateReason = createAsyncThunk("inventory/reasons/deactivate", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try {
        return await reasonService.deactivate(tenantSlug, id);
    } catch (error) {
        return rejectWithValue(handleError(error));
    }
});

const reasonSlice = createSlice({
    name: "inventory/reasons",
    initialState,
    reducers: {
        resetReasonDetail(state) {
            state.detail = initialState.detail;
        },
        clearReasonError(state) {
            state.list.error = null;
            state.detail.error = null;
            state.mutation.error = null;
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchReasons.pending, (state) => { state.list.loading = true; state.list.error = null; })
            .addCase(fetchReasons.fulfilled, (state, action) => {
                state.list.loading = false;
                state.list.items = action.payload.items;
                state.list.page = Number(action.payload.pagination.page || 1);
                state.list.pageSize = Number(action.payload.pagination.page_size || 25);
                state.list.totalCount = Number(action.payload.pagination.total_count || 0);
                state.list.totalPages = Number(action.payload.pagination.total_pages || 0);
                state.list.next = action.payload.pagination.next || null;
                state.list.previous = action.payload.pagination.previous || null;
            })
            .addCase(fetchReasons.rejected, (state, action) => { state.list.loading = false; state.list.error = action.payload as InventorySliceError; })

            .addCase(fetchReasonDetail.pending, (state) => { state.detail.loading = true; state.detail.error = null; })
            .addCase(fetchReasonDetail.fulfilled, (state, action) => { state.detail.loading = false; state.detail.item = action.payload; })
            .addCase(fetchReasonDetail.rejected, (state, action) => { state.detail.loading = false; state.detail.error = action.payload as InventorySliceError; })

            .addCase(createReason.pending, (state) => { state.mutation.loading = true; state.mutation.error = null; })
            .addCase(createReason.fulfilled, (state, action) => { state.mutation.loading = false; state.mutation.lastCompletedAt = new Date().toISOString(); state.list.items.unshift(action.payload); })
            .addCase(createReason.rejected, (state, action) => { state.mutation.loading = false; state.mutation.error = action.payload as InventorySliceError; })

            .addCase(updateReason.fulfilled, (state, action) => {
                state.mutation.loading = false;
                state.mutation.lastCompletedAt = new Date().toISOString();
                const index = state.list.items.findIndex(i => i.id === action.payload.id);
                if (index !== -1) state.list.items[index] = action.payload;
                if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload;
            })
            .addCase(activateReason.fulfilled, (state, action) => {
                const index = state.list.items.findIndex(i => i.id === action.payload.id);
                if (index !== -1) state.list.items[index] = action.payload;
                if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload;
            })
            .addCase(deactivateReason.fulfilled, (state, action) => {
                const index = state.list.items.findIndex(i => i.id === action.payload.id);
                if (index !== -1) state.list.items[index] = action.payload;
                if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload;
            })
            .addCase(deleteReason.fulfilled, (state, action) => {
                state.mutation.lastCompletedAt = new Date().toISOString();
                state.list.items = state.list.items.filter(i => i.id !== action.payload);
                if (state.detail.item?.id === action.payload) state.detail.item = null;
            });
    },
});

export const { resetReasonDetail, clearReasonError } = reasonSlice.actions;
export const reasonReducer = reasonSlice.reducer;