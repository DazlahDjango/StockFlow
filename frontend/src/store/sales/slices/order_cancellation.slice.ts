// frontend/src/store/sales/order_cancellation.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { orderCancellationService } from "@/services/sales";
import type {
    Cancellation,
    CancellationApprovePayload,
    CancellationFilters,
    CancellationListItem,
    CancellationRejectPayload,
    CancellationRequestPayload,
    SalesOrder,
} from "@/types/sales";
import type { SalesDetailState, SalesEntityState } from "../types";
import { applyDetail, applyError, applyLoading, applyPaginated, emptyDetailState, emptyEntityState, type PaginatedPayload } from "./shared";

export const fetchCancellations = createAsyncThunk<PaginatedPayload<CancellationListItem>, { tenantSlug: string; filters?: CancellationFilters }>(
    "sales/cancellations/fetchList",
    async ({ tenantSlug, filters }) => orderCancellationService.list(tenantSlug, filters ?? {}),
);

export const fetchCancellation = createAsyncThunk<Cancellation, { tenantSlug: string; cancellationId: string }>(
    "sales/cancellations/fetchDetail",
    async ({ tenantSlug, cancellationId }) => orderCancellationService.get(tenantSlug, cancellationId),
);

export const requestCancellation = createAsyncThunk<Cancellation, { tenantSlug: string; payload: CancellationRequestPayload }>(
    "sales/cancellations/request",
    async ({ tenantSlug, payload }) => orderCancellationService.requestCancellation(tenantSlug, payload),
);

export const approveCancellation = createAsyncThunk<Cancellation, { tenantSlug: string; cancellationId: string; payload?: CancellationApprovePayload }>(
    "sales/cancellations/approve",
    async ({ tenantSlug, cancellationId, payload }) => orderCancellationService.approve(tenantSlug, cancellationId, payload ?? {}),
);

export const rejectCancellation = createAsyncThunk<Cancellation, { tenantSlug: string; cancellationId: string; payload: CancellationRejectPayload }>(
    "sales/cancellations/reject",
    async ({ tenantSlug, cancellationId, payload }) => orderCancellationService.reject(tenantSlug, cancellationId, payload),
);

export const fetchCancellationOrder = createAsyncThunk<SalesOrder, { tenantSlug: string; cancellationId: string }>(
    "sales/cancellations/fetchOrder",
    async ({ tenantSlug, cancellationId }) => orderCancellationService.order(tenantSlug, cancellationId),
);

interface CancellationSliceState {
    cancellations: SalesEntityState<Cancellation, CancellationListItem>;
    cancellationDetail: SalesDetailState<Cancellation>;
    cancellationOrder: SalesDetailState<SalesOrder>;
}

const initialState: CancellationSliceState = {
    cancellations: emptyEntityState<Cancellation, CancellationListItem>(),
    cancellationDetail: emptyDetailState<Cancellation>(),
    cancellationOrder: emptyDetailState<SalesOrder>(),
};

export const orderCancellationSlice = createSlice({
    name: "salesCancellations",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder
            .addCase(fetchCancellations.pending, (state) => applyLoading(state.cancellations))
            .addCase(fetchCancellations.fulfilled, (state, action) => applyPaginated<Cancellation, CancellationListItem>(state.cancellations, action))
            .addCase(fetchCancellations.rejected, (state, action) => applyError(state.cancellations, action.error.message ?? "Failed to fetch cancellations"))

            .addCase(fetchCancellation.pending, (state) => applyLoading(state.cancellationDetail))
            .addCase(fetchCancellation.fulfilled, (state, action) => applyDetail(state.cancellationDetail, action))
            .addCase(fetchCancellation.rejected, (state, action) => applyError(state.cancellationDetail, action.error.message ?? "Failed to fetch cancellation"))

            .addCase(requestCancellation.fulfilled, (state, action) => {
                state.cancellationDetail.data = action.payload;
                state.cancellationDetail.lastUpdated = Date.now();
            })
            .addCase(approveCancellation.fulfilled, (state, action) => {
                state.cancellationDetail.data = action.payload;
                state.cancellationDetail.lastUpdated = Date.now();
            })
            .addCase(rejectCancellation.fulfilled, (state, action) => {
                state.cancellationDetail.data = action.payload;
                state.cancellationDetail.lastUpdated = Date.now();
            })

            .addCase(fetchCancellationOrder.pending, (state) => applyLoading(state.cancellationOrder))
            .addCase(fetchCancellationOrder.fulfilled, (state, action) => applyDetail(state.cancellationOrder, action))
            .addCase(fetchCancellationOrder.rejected, (state, action) => applyError(state.cancellationOrder, action.error.message ?? "Failed to fetch cancellation order"));
    },
});

export default orderCancellationSlice.reducer;