import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { reservationService } from "@/services/inventory";
import type { ReservationState, InventorySliceError } from "../types";
import type { CreateReservationPayload } from "@/types/inventory";

const initialState: ReservationState = {
    list: { items: [], page: 1, pageSize: 25, totalCount: 0, totalPages: 0, next: null, previous: null, loading: false, error: null },
    detail: { item: null, loading: false, error: null },
    mutation: { loading: false, error: null, lastCompletedAt: null },
};

const handleError = (error: unknown): InventorySliceError => {
    const err = error as any;
    return { code: err.code || "unknown", message: err.message || "An error occurred", status: err.status || 500, details: err.details || [] };
};

export const fetchReservations = createAsyncThunk("inventory/reservations/fetchList", async ({ tenantSlug, filters }: { tenantSlug: string; filters?: Record<string, unknown> }, { rejectWithValue }) => {
    try { return await reservationService.list(tenantSlug, filters); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const fetchReservationDetail = createAsyncThunk("inventory/reservations/fetchDetail", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await reservationService.detail(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const createReservation = createAsyncThunk("inventory/reservations/create", async ({ tenantSlug, payload }: { tenantSlug: string; payload: CreateReservationPayload }, { rejectWithValue }) => {
    try { return await reservationService.create(tenantSlug, payload); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const releaseReservation = createAsyncThunk("inventory/reservations/release", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await reservationService.release(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

export const expireReservation = createAsyncThunk("inventory/reservations/expire", async ({ tenantSlug, id }: { tenantSlug: string; id: string }, { rejectWithValue }) => {
    try { return await reservationService.expire(tenantSlug, id); } catch (error) { return rejectWithValue(handleError(error)); }
});

const reservationSlice = createSlice({
    name: "inventory/reservations",
    initialState,
    reducers: {
        clearReservationError(state) { state.list.error = null; state.detail.error = null; state.mutation.error = null; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchReservations.pending, (state) => { state.list.loading = true; state.list.error = null; })
            .addCase(fetchReservations.fulfilled, (state, action) => { state.list.loading = false; state.list.items = action.payload.items; state.list.totalCount = Number(action.payload.pagination.total_count || 0); })
            .addCase(fetchReservations.rejected, (state, action) => { state.list.loading = false; state.list.error = action.payload as InventorySliceError; })

            .addCase(fetchReservationDetail.pending, (state) => { state.detail.loading = true; state.detail.error = null; })
            .addCase(fetchReservationDetail.fulfilled, (state, action) => { state.detail.loading = false; state.detail.item = action.payload; })
            .addCase(fetchReservationDetail.rejected, (state, action) => { state.detail.loading = false; state.detail.error = action.payload as InventorySliceError; })

            .addCase(createReservation.pending, (state) => { state.mutation.loading = true; state.mutation.error = null; })
            .addCase(createReservation.fulfilled, (state, action) => { state.mutation.loading = false; state.mutation.lastCompletedAt = new Date().toISOString(); state.list.items.unshift(action.payload); })
            .addCase(createReservation.rejected, (state, action) => { state.mutation.loading = false; state.mutation.error = action.payload as InventorySliceError; })

            .addCase(releaseReservation.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); const idx = state.list.items.findIndex(i => i.id === action.payload.id); if (idx !== -1) state.list.items[idx] = action.payload; if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload; })
            .addCase(expireReservation.fulfilled, (state, action) => { state.mutation.lastCompletedAt = new Date().toISOString(); const idx = state.list.items.findIndex(i => i.id === action.payload.id); if (idx !== -1) state.list.items[idx] = action.payload; if (state.detail.item?.id === action.payload.id) state.detail.item = action.payload; });
    },
});

export const { clearReservationError } = reservationSlice.actions;
export const reservationReducer = reservationSlice.reducer;