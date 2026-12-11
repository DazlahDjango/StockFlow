// frontend/src/store/sales/reservation.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { reservationService } from "@/services/sales";
import type {
    Reservation,
    ReservationCreatePayload,
    ReservationFilters,
    ReservationListItem,
    ReservationReleasePayload,
    ReservationReserveOrderPayload,
} from "@/types/sales";
import type { SalesAsyncState, SalesDetailState, SalesEntityState } from "../types";
import { applyDetail, applyError, applyLoading, applyPaginated, emptyAsyncState, emptyDetailState, emptyEntityState, type PaginatedPayload } from "./shared";

export const fetchReservations = createAsyncThunk<PaginatedPayload<ReservationListItem>, { tenantSlug: string; filters?: ReservationFilters }>(
    "sales/reservations/fetchList",
    async ({ tenantSlug, filters }) => reservationService.list(tenantSlug, filters ?? {}),
);

export const fetchReservation = createAsyncThunk<Reservation, { tenantSlug: string; reservationId: string }>(
    "sales/reservations/fetchDetail",
    async ({ tenantSlug, reservationId }) => reservationService.get(tenantSlug, reservationId),
);

export const createReservation = createAsyncThunk<Reservation, { tenantSlug: string; payload: ReservationCreatePayload }>(
    "sales/reservations/create",
    async ({ tenantSlug, payload }) => reservationService.create(tenantSlug, payload),
);

export const releaseReservation = createAsyncThunk<Reservation, { tenantSlug: string; reservationId: string; payload?: ReservationReleasePayload }>(
    "sales/reservations/release",
    async ({ tenantSlug, reservationId, payload }) => reservationService.release(tenantSlug, reservationId, payload ?? {}),
);

export const reserveOrder = createAsyncThunk<ReservationListItem[], { tenantSlug: string; payload: ReservationReserveOrderPayload }>(
    "sales/reservations/reserveOrder",
    async ({ tenantSlug, payload }) => reservationService.reserveOrder(tenantSlug, payload),
);

export const fetchExpiringReservations = createAsyncThunk<ReservationListItem[], { tenantSlug: string }>(
    "sales/reservations/fetchExpiring",
    async ({ tenantSlug }) => reservationService.expiring(tenantSlug),
);

interface ReservationSliceState {
    reservations: SalesEntityState<Reservation, ReservationListItem>;
    reservationDetail: SalesDetailState<Reservation>;
    reservationsExpiring: SalesAsyncState & { items: ReservationListItem[] };
}

const initialState: ReservationSliceState = {
    reservations: emptyEntityState<Reservation, ReservationListItem>(),
    reservationDetail: emptyDetailState<Reservation>(),
    reservationsExpiring: { ...emptyAsyncState(), items: [] },
};

export const reservationSlice = createSlice({
    name: "salesReservations",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder
            .addCase(fetchReservations.pending, (state) => applyLoading(state.reservations))
            .addCase(fetchReservations.fulfilled, (state, action) => applyPaginated<Reservation, ReservationListItem>(state.reservations, action))
            .addCase(fetchReservations.rejected, (state, action) => applyError(state.reservations, action.error.message ?? "Failed to fetch reservations"))

            .addCase(fetchReservation.pending, (state) => applyLoading(state.reservationDetail))
            .addCase(fetchReservation.fulfilled, (state, action) => applyDetail(state.reservationDetail, action))
            .addCase(fetchReservation.rejected, (state, action) => applyError(state.reservationDetail, action.error.message ?? "Failed to fetch reservation"))

            .addCase(createReservation.fulfilled, (state, action) => {
                state.reservationDetail.data = action.payload;
                state.reservationDetail.lastUpdated = Date.now();
            })
            .addCase(releaseReservation.fulfilled, (state, action) => {
                state.reservationDetail.data = action.payload;
                state.reservationDetail.lastUpdated = Date.now();
            })

            .addCase(fetchExpiringReservations.pending, (state) => applyLoading(state.reservationsExpiring))
            .addCase(fetchExpiringReservations.fulfilled, (state, action) => {
                state.reservationsExpiring.loading = false;
                state.reservationsExpiring.error = null;
                state.reservationsExpiring.lastUpdated = Date.now();
                state.reservationsExpiring.items = action.payload;
            })
            .addCase(fetchExpiringReservations.rejected, (state, action) => applyError(state.reservationsExpiring, action.error.message ?? "Failed to fetch expiring reservations"));
    },
});

export default reservationSlice.reducer;