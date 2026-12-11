// frontend/src/store/sales/fulfilment.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { fulfilmentService } from "@/services/sales";
import type {
    Fulfilment,
    FulfilmentCancelPayload,
    FulfilmentCreatePayload,
    FulfilmentFailPayload,
    FulfilmentFilters,
    FulfilmentListItem,
    FulfilmentPackCompletePayload,
    FulfilmentPackRecordPayload,
    FulfilmentPickCancelPayload,
    FulfilmentPickCompletePayload,
    FulfilmentPickRecordPayload,
    FulfilmentPickStartPayload,
    FulfilmentReversePayload,
} from "@/types/sales";
import type { SalesDetailState, SalesEntityState } from "../types";
import { applyDetail, applyError, applyLoading, applyPaginated, emptyDetailState, emptyEntityState, type PaginatedPayload } from "./shared";

export const fetchFulfilments = createAsyncThunk<PaginatedPayload<FulfilmentListItem>, { tenantSlug: string; filters?: FulfilmentFilters }>(
    "sales/fulfilments/fetchList",
    async ({ tenantSlug, filters }) => fulfilmentService.list(tenantSlug, filters ?? {}),
);

export const fetchFulfilment = createAsyncThunk<Fulfilment, { tenantSlug: string; fulfilmentId: string }>(
    "sales/fulfilments/fetchDetail",
    async ({ tenantSlug, fulfilmentId }) => fulfilmentService.get(tenantSlug, fulfilmentId),
);

export const createFulfilment = createAsyncThunk<Fulfilment, { tenantSlug: string; payload: FulfilmentCreatePayload }>(
    "sales/fulfilments/create",
    async ({ tenantSlug, payload }) => fulfilmentService.create(tenantSlug, payload),
);

export const startPicking = createAsyncThunk<Fulfilment, { tenantSlug: string; fulfilmentId: string; payload?: FulfilmentPickStartPayload }>(
    "sales/fulfilments/startPicking",
    async ({ tenantSlug, fulfilmentId, payload }) => fulfilmentService.startPicking(tenantSlug, fulfilmentId, payload ?? {}),
);

export const recordPick = createAsyncThunk<Fulfilment, { tenantSlug: string; fulfilmentId: string; payload: FulfilmentPickRecordPayload }>(
    "sales/fulfilments/recordPick",
    async ({ tenantSlug, fulfilmentId, payload }) => fulfilmentService.recordPick(tenantSlug, fulfilmentId, payload),
);

export const completePicking = createAsyncThunk<Fulfilment, { tenantSlug: string; fulfilmentId: string; payload?: FulfilmentPickCompletePayload }>(
    "sales/fulfilments/completePicking",
    async ({ tenantSlug, fulfilmentId, payload }) => fulfilmentService.completePicking(tenantSlug, fulfilmentId, payload ?? {}),
);

export const cancelPicking = createAsyncThunk<Fulfilment, { tenantSlug: string; fulfilmentId: string; payload: FulfilmentPickCancelPayload }>(
    "sales/fulfilments/cancelPicking",
    async ({ tenantSlug, fulfilmentId, payload }) => fulfilmentService.cancelPicking(tenantSlug, fulfilmentId, payload),
);

export const startPacking = createAsyncThunk<Fulfilment, { tenantSlug: string; fulfilmentId: string }>(
    "sales/fulfilments/startPacking",
    async ({ tenantSlug, fulfilmentId }) => fulfilmentService.startPacking(tenantSlug, fulfilmentId),
);

export const recordPack = createAsyncThunk<Fulfilment, { tenantSlug: string; fulfilmentId: string; payload: FulfilmentPackRecordPayload }>(
    "sales/fulfilments/recordPack",
    async ({ tenantSlug, fulfilmentId, payload }) => fulfilmentService.recordPack(tenantSlug, fulfilmentId, payload),
);

export const completePacking = createAsyncThunk<Fulfilment, { tenantSlug: string; fulfilmentId: string; payload?: FulfilmentPackCompletePayload }>(
    "sales/fulfilments/completePacking",
    async ({ tenantSlug, fulfilmentId, payload }) => fulfilmentService.completePacking(tenantSlug, fulfilmentId, payload ?? {}),
);

export const markReadyForDispatch = createAsyncThunk<Fulfilment, { tenantSlug: string; fulfilmentId: string }>(
    "sales/fulfilments/markReadyForDispatch",
    async ({ tenantSlug, fulfilmentId }) => fulfilmentService.markReadyForDispatch(tenantSlug, fulfilmentId),
);

export const failPacking = createAsyncThunk<Fulfilment, { tenantSlug: string; fulfilmentId: string; payload: FulfilmentFailPayload }>(
    "sales/fulfilments/failPacking",
    async ({ tenantSlug, fulfilmentId, payload }) => fulfilmentService.failPacking(tenantSlug, fulfilmentId, payload),
);

export const cancelFulfilment = createAsyncThunk<Fulfilment, { tenantSlug: string; fulfilmentId: string; payload: FulfilmentCancelPayload }>(
    "sales/fulfilments/cancel",
    async ({ tenantSlug, fulfilmentId, payload }) => fulfilmentService.cancel(tenantSlug, fulfilmentId, payload),
);

export const failFulfilment = createAsyncThunk<Fulfilment, { tenantSlug: string; fulfilmentId: string; payload: FulfilmentFailPayload }>(
    "sales/fulfilments/fail",
    async ({ tenantSlug, fulfilmentId, payload }) => fulfilmentService.fail(tenantSlug, fulfilmentId, payload),
);

export const reverseFulfilment = createAsyncThunk<Fulfilment, { tenantSlug: string; fulfilmentId: string; payload: FulfilmentReversePayload }>(
    "sales/fulfilments/reverse",
    async ({ tenantSlug, fulfilmentId, payload }) => fulfilmentService.reverse(tenantSlug, fulfilmentId, payload),
);

export const reopenFulfilment = createAsyncThunk<Fulfilment, { tenantSlug: string; fulfilmentId: string }>(
    "sales/fulfilments/reopen",
    async ({ tenantSlug, fulfilmentId }) => fulfilmentService.reopen(tenantSlug, fulfilmentId),
);

interface FulfilmentSliceState {
    fulfilments: SalesEntityState<Fulfilment, FulfilmentListItem>;
    fulfilmentDetail: SalesDetailState<Fulfilment>;
}

const initialState: FulfilmentSliceState = {
    fulfilments: emptyEntityState<Fulfilment, FulfilmentListItem>(),
    fulfilmentDetail: emptyDetailState<Fulfilment>(),
};

const applyFulfilmentMutation = (state: FulfilmentSliceState, payload: Fulfilment): void => {
    state.fulfilmentDetail.data = payload;
    state.fulfilmentDetail.lastUpdated = Date.now();
    state.fulfilments.byId[payload.id] = payload;
    const idx = state.fulfilments.items.findIndex((f) => f.id === payload.id);
    if (idx >= 0) {
        state.fulfilments.items[idx] = { ...state.fulfilments.items[idx], ...payload } as FulfilmentListItem;
    }
};

export const fulfilmentSlice = createSlice({
    name: "salesFulfilments",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder
            .addCase(fetchFulfilments.pending, (state) => applyLoading(state.fulfilments))
            .addCase(fetchFulfilments.fulfilled, (state, action) => applyPaginated<Fulfilment, FulfilmentListItem>(state.fulfilments, action))
            .addCase(fetchFulfilments.rejected, (state, action) => applyError(state.fulfilments, action.error.message ?? "Failed to fetch fulfilments"))

            .addCase(fetchFulfilment.pending, (state) => applyLoading(state.fulfilmentDetail))
            .addCase(fetchFulfilment.fulfilled, (state, action) => applyDetail(state.fulfilmentDetail, action))
            .addCase(fetchFulfilment.rejected, (state, action) => applyError(state.fulfilmentDetail, action.error.message ?? "Failed to fetch fulfilment"))

            .addCase(createFulfilment.fulfilled, (state, action) => applyFulfilmentMutation(state, action.payload))
            .addCase(startPicking.fulfilled, (state, action) => applyFulfilmentMutation(state, action.payload))
            .addCase(recordPick.fulfilled, (state, action) => applyFulfilmentMutation(state, action.payload))
            .addCase(completePicking.fulfilled, (state, action) => applyFulfilmentMutation(state, action.payload))
            .addCase(cancelPicking.fulfilled, (state, action) => applyFulfilmentMutation(state, action.payload))
            .addCase(startPacking.fulfilled, (state, action) => applyFulfilmentMutation(state, action.payload))
            .addCase(recordPack.fulfilled, (state, action) => applyFulfilmentMutation(state, action.payload))
            .addCase(completePacking.fulfilled, (state, action) => applyFulfilmentMutation(state, action.payload))
            .addCase(markReadyForDispatch.fulfilled, (state, action) => applyFulfilmentMutation(state, action.payload))
            .addCase(failPacking.fulfilled, (state, action) => applyFulfilmentMutation(state, action.payload))
            .addCase(cancelFulfilment.fulfilled, (state, action) => applyFulfilmentMutation(state, action.payload))
            .addCase(failFulfilment.fulfilled, (state, action) => applyFulfilmentMutation(state, action.payload))
            .addCase(reverseFulfilment.fulfilled, (state, action) => applyFulfilmentMutation(state, action.payload))
            .addCase(reopenFulfilment.fulfilled, (state, action) => applyFulfilmentMutation(state, action.payload));
    },
});

export default fulfilmentSlice.reducer;