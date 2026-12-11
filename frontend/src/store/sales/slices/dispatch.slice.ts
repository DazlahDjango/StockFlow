// frontend/src/store/sales/dispatch.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { dispatchService } from "@/services/sales";
import type {
    Dispatch,
    DispatchCancelPayload,
    DispatchCreatePayload,
    DispatchDeliverPayload,
    DispatchFailPayload,
    DispatchFilters,
    DispatchListItem,
} from "@/types/sales";
import type { SalesDetailState, SalesEntityState } from "../types";
import { applyDetail, applyError, applyLoading, applyPaginated, emptyDetailState, emptyEntityState, type PaginatedPayload } from "./shared";

export const fetchDispatches = createAsyncThunk<PaginatedPayload<DispatchListItem>, { tenantSlug: string; filters?: DispatchFilters }>(
    "sales/dispatches/fetchList",
    async ({ tenantSlug, filters }) => dispatchService.list(tenantSlug, filters ?? {}),
);

export const fetchDispatch = createAsyncThunk<Dispatch, { tenantSlug: string; dispatchId: string }>(
    "sales/dispatches/fetchDetail",
    async ({ tenantSlug, dispatchId }) => dispatchService.get(tenantSlug, dispatchId),
);

export const createDispatch = createAsyncThunk<Dispatch, { tenantSlug: string; payload: DispatchCreatePayload }>(
    "sales/dispatches/create",
    async ({ tenantSlug, payload }) => dispatchService.create(tenantSlug, payload),
);

export const markDispatchReady = createAsyncThunk<Dispatch, { tenantSlug: string; dispatchId: string }>(
    "sales/dispatches/markReady",
    async ({ tenantSlug, dispatchId }) => dispatchService.markReady(tenantSlug, dispatchId),
);

export const markDispatchInTransit = createAsyncThunk<Dispatch, { tenantSlug: string; dispatchId: string }>(
    "sales/dispatches/markInTransit",
    async ({ tenantSlug, dispatchId }) => dispatchService.markInTransit(tenantSlug, dispatchId),
);

export const markDispatchDelivered = createAsyncThunk<Dispatch, { tenantSlug: string; dispatchId: string; payload?: DispatchDeliverPayload }>(
    "sales/dispatches/markDelivered",
    async ({ tenantSlug, dispatchId, payload }) => dispatchService.markDelivered(tenantSlug, dispatchId, payload ?? {}),
);

export const markDispatchFailed = createAsyncThunk<Dispatch, { tenantSlug: string; dispatchId: string; payload: DispatchFailPayload }>(
    "sales/dispatches/markFailed",
    async ({ tenantSlug, dispatchId, payload }) => dispatchService.markFailed(tenantSlug, dispatchId, payload),
);

export const cancelDispatch = createAsyncThunk<Dispatch, { tenantSlug: string; dispatchId: string; payload: DispatchCancelPayload }>(
    "sales/dispatches/cancel",
    async ({ tenantSlug, dispatchId, payload }) => dispatchService.cancel(tenantSlug, dispatchId, payload),
);

interface DispatchSliceState {
    dispatches: SalesEntityState<Dispatch, DispatchListItem>;
    dispatchDetail: SalesDetailState<Dispatch>;
}

const initialState: DispatchSliceState = {
    dispatches: emptyEntityState<Dispatch, DispatchListItem>(),
    dispatchDetail: emptyDetailState<Dispatch>(),
};

const applyDispatchMutation = (state: DispatchSliceState, payload: Dispatch): void => {
    state.dispatchDetail.data = payload;
    state.dispatchDetail.lastUpdated = Date.now();
    state.dispatches.byId[payload.id] = payload;
    const idx = state.dispatches.items.findIndex((d) => d.id === payload.id);
    if (idx >= 0) {
        state.dispatches.items[idx] = { ...state.dispatches.items[idx], ...payload } as DispatchListItem;
    }
};

export const dispatchSlice = createSlice({
    name: "salesDispatches",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder
            .addCase(fetchDispatches.pending, (state) => applyLoading(state.dispatches))
            .addCase(fetchDispatches.fulfilled, (state, action) => applyPaginated<Dispatch, DispatchListItem>(state.dispatches, action))
            .addCase(fetchDispatches.rejected, (state, action) => applyError(state.dispatches, action.error.message ?? "Failed to fetch dispatches"))

            .addCase(fetchDispatch.pending, (state) => applyLoading(state.dispatchDetail))
            .addCase(fetchDispatch.fulfilled, (state, action) => applyDetail(state.dispatchDetail, action))
            .addCase(fetchDispatch.rejected, (state, action) => applyError(state.dispatchDetail, action.error.message ?? "Failed to fetch dispatch"))

            .addCase(createDispatch.fulfilled, (state, action) => applyDispatchMutation(state, action.payload))
            .addCase(markDispatchReady.fulfilled, (state, action) => applyDispatchMutation(state, action.payload))
            .addCase(markDispatchInTransit.fulfilled, (state, action) => applyDispatchMutation(state, action.payload))
            .addCase(markDispatchDelivered.fulfilled, (state, action) => applyDispatchMutation(state, action.payload))
            .addCase(markDispatchFailed.fulfilled, (state, action) => applyDispatchMutation(state, action.payload))
            .addCase(cancelDispatch.fulfilled, (state, action) => applyDispatchMutation(state, action.payload));
    },
});

export default dispatchSlice.reducer;