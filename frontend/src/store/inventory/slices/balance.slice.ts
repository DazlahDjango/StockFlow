import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { balanceService } from "@/services/inventory";
import type { BalanceState, InventorySliceError } from "../types";

const initialState: BalanceState = {
    list: { items: [], page: 1, pageSize: 25, totalCount: 0, totalPages: 0, next: null, previous: null, loading: false, error: null },
    detail: { item: null, loading: false, error: null },
    availability: { item: null, loading: false, error: null },
};

const handleError = (error: unknown): InventorySliceError => {
    const err = error as any;
    return { code: err.code || "unknown", message: err.message || "An error occurred", status: err.status || 500, details: err.details || [] };
};

export const fetchBalances = createAsyncThunk("inventory/balances/fetchList", async ({ tenantSlug, filters }: { tenantSlug: string; filters?: Record<string, unknown> }, { rejectWithValue }) => {
    try { return await balanceService.list(tenantSlug, filters); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const fetchBalanceDetail = createAsyncThunk("inventory/balances/fetchDetail", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await balanceService.detail(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const fetchAvailability = createAsyncThunk("inventory/balances/fetchAvailability", async ({ tenantSlug, filters }: { tenantSlug: string; filters: { product: string, warehouse?: string } }, { rejectWithValue }) => {
    try { return await balanceService.availability(tenantSlug, filters); } catch (error) { return rejectWithValue(handleError(error)); }
});

const balanceSlice = createSlice({
    name: "inventory/balances",
    initialState,
    reducers: {
        clearBalanceError(state) { state.list.error = null; state.detail.error = null; state.availability.error = null; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchBalances.pending, (state) => { state.list.loading = true; state.list.error = null; })
            .addCase(fetchBalances.fulfilled, (state, action) => {
                state.list.loading = false;
                state.list.items = action.payload.items;
                state.list.page = Number(action.payload.pagination.page || 1);
                state.list.pageSize = Number(action.payload.pagination.page_size || 25);
                state.list.totalCount = Number(action.payload.pagination.total_count || 0);
            })
            .addCase(fetchBalances.rejected, (state, action) => { state.list.loading = false; state.list.error = action.payload as InventorySliceError; })

            .addCase(fetchBalanceDetail.pending, (state) => { state.detail.loading = true; state.detail.error = null; })
            .addCase(fetchBalanceDetail.fulfilled, (state, action) => { state.detail.loading = false; state.detail.item = action.payload; })
            .addCase(fetchBalanceDetail.rejected, (state, action) => { state.detail.loading = false; state.detail.error = action.payload as InventorySliceError; })

            .addCase(fetchAvailability.pending, (state) => { state.availability.loading = true; state.availability.error = null; })
            .addCase(fetchAvailability.fulfilled, (state, action) => { state.availability.loading = false; state.availability.item = action.payload; })
            .addCase(fetchAvailability.rejected, (state, action) => { state.availability.loading = false; state.availability.error = action.payload as InventorySliceError; });
    },
});

export const { clearBalanceError } = balanceSlice.actions;
export const balanceReducer = balanceSlice.reducer;