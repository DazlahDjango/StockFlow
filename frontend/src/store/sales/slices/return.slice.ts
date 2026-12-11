// frontend/src/store/sales/return.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { returnOrderService } from "@/services/sales";
import type {
    ReturnOrder,
    ReturnOrderBulkDispositionPayload,
    ReturnOrderCancelPayload,
    ReturnOrderCompleteInspectionPayload,
    ReturnOrderCreatePayload,
    ReturnOrderDecisionPayload,
    ReturnOrderFilters,
    ReturnOrderLineDispositionPayload,
    ReturnOrderLineReceivedPayload,
    ReturnOrderListItem,
    ReturnOrderReceivePayload,
    ReturnOrderReversePayload,
    ReturnOrderUpdateLinesPayload,
    ReturnOrderWriteOffPayload,
    ReturnReasonListResponse,
} from "@/types/sales";
import type { SalesDetailState, SalesEntityState } from "../types";
import { applyDetail, applyError, applyLoading, applyPaginated, emptyDetailState, emptyEntityState, type PaginatedPayload } from "./shared";

export const fetchReturns = createAsyncThunk<PaginatedPayload<ReturnOrderListItem>, { tenantSlug: string; filters?: ReturnOrderFilters }>(
    "sales/returns/fetchList",
    async ({ tenantSlug, filters }) => returnOrderService.list(tenantSlug, filters ?? {}),
);

export const fetchReturn = createAsyncThunk<ReturnOrder, { tenantSlug: string; returnId: string }>(
    "sales/returns/fetchDetail",
    async ({ tenantSlug, returnId }) => returnOrderService.get(tenantSlug, returnId),
);

export const createReturn = createAsyncThunk<ReturnOrder, { tenantSlug: string; payload: ReturnOrderCreatePayload }>(
    "sales/returns/create",
    async ({ tenantSlug, payload }) => returnOrderService.create(tenantSlug, payload),
);

export const updateReturnLines = createAsyncThunk<ReturnOrder, { tenantSlug: string; returnId: string; payload: ReturnOrderUpdateLinesPayload }>(
    "sales/returns/updateLines",
    async ({ tenantSlug, returnId, payload }) => returnOrderService.updateLines(tenantSlug, returnId, payload),
);

export const submitReturn = createAsyncThunk<ReturnOrder, { tenantSlug: string; returnId: string }>(
    "sales/returns/submit",
    async ({ tenantSlug, returnId }) => returnOrderService.submit(tenantSlug, returnId),
);

export const approveReturn = createAsyncThunk<ReturnOrder, { tenantSlug: string; returnId: string; payload?: ReturnOrderDecisionPayload }>(
    "sales/returns/approve",
    async ({ tenantSlug, returnId, payload }) => returnOrderService.approve(tenantSlug, returnId, payload ?? { action: "approve" }),
);

export const rejectReturn = createAsyncThunk<ReturnOrder, { tenantSlug: string; returnId: string; payload: ReturnOrderDecisionPayload }>(
    "sales/returns/reject",
    async ({ tenantSlug, returnId, payload }) => returnOrderService.reject(tenantSlug, returnId, payload),
);

export const receiveReturn = createAsyncThunk<ReturnOrder, { tenantSlug: string; returnId: string; payload?: ReturnOrderReceivePayload }>(
    "sales/returns/receive",
    async ({ tenantSlug, returnId, payload }) => returnOrderService.receive(tenantSlug, returnId, payload ?? {}),
);

export const recordReturnLineReceived = createAsyncThunk<ReturnOrder, { tenantSlug: string; returnId: string; payload: ReturnOrderLineReceivedPayload }>(
    "sales/returns/recordLineReceived",
    async ({ tenantSlug, returnId, payload }) => returnOrderService.recordLineReceived(tenantSlug, returnId, payload),
);

export const completeReturnInspection = createAsyncThunk<ReturnOrder, { tenantSlug: string; returnId: string; payload?: ReturnOrderCompleteInspectionPayload }>(
    "sales/returns/completeInspection",
    async ({ tenantSlug, returnId, payload }) => returnOrderService.completeInspection(tenantSlug, returnId, payload ?? {}),
);

export const setReturnLineDisposition = createAsyncThunk<ReturnOrder, { tenantSlug: string; returnId: string; payload: ReturnOrderLineDispositionPayload }>(
    "sales/returns/lineDisposition",
    async ({ tenantSlug, returnId, payload }) => returnOrderService.setLineDisposition(tenantSlug, returnId, payload),
);

export const setReturnBulkDisposition = createAsyncThunk<ReturnOrder, { tenantSlug: string; returnId: string; payload: ReturnOrderBulkDispositionPayload }>(
    "sales/returns/bulkDisposition",
    async ({ tenantSlug, returnId, payload }) => returnOrderService.setBulkDisposition(tenantSlug, returnId, payload),
);

export const restockReturn = createAsyncThunk<ReturnOrder, { tenantSlug: string; returnId: string }>(
    "sales/returns/restock",
    async ({ tenantSlug, returnId }) => returnOrderService.restock(tenantSlug, returnId),
);

export const writeOffReturn = createAsyncThunk<ReturnOrder, { tenantSlug: string; returnId: string; payload?: ReturnOrderWriteOffPayload }>(
    "sales/returns/writeOff",
    async ({ tenantSlug, returnId, payload }) => returnOrderService.writeOff(tenantSlug, returnId, payload ?? {}),
);

export const cancelReturn = createAsyncThunk<ReturnOrder, { tenantSlug: string; returnId: string; payload: ReturnOrderCancelPayload }>(
    "sales/returns/cancel",
    async ({ tenantSlug, returnId, payload }) => returnOrderService.cancel(tenantSlug, returnId, payload),
);

export const reverseReturn = createAsyncThunk<ReturnOrder, { tenantSlug: string; returnId: string; payload: ReturnOrderReversePayload }>(
    "sales/returns/reverse",
    async ({ tenantSlug, returnId, payload }) => returnOrderService.reverse(tenantSlug, returnId, payload),
);

export const fetchReturnReasons = createAsyncThunk<ReturnReasonListResponse, { tenantSlug: string }>(
    "sales/returns/fetchReasons",
    async ({ tenantSlug }) => returnOrderService.reasons(tenantSlug),
);

interface ReturnSliceState {
    returns: SalesEntityState<ReturnOrder, ReturnOrderListItem>;
    returnDetail: SalesDetailState<ReturnOrder>;
    returnReasons: SalesDetailState<ReturnReasonListResponse>;
}

const initialState: ReturnSliceState = {
    returns: emptyEntityState<ReturnOrder, ReturnOrderListItem>(),
    returnDetail: emptyDetailState<ReturnOrder>(),
    returnReasons: emptyDetailState<ReturnReasonListResponse>(),
};

const applyReturnMutation = (state: ReturnSliceState, payload: ReturnOrder): void => {
    state.returnDetail.data = payload;
    state.returnDetail.lastUpdated = Date.now();
    state.returns.byId[payload.id] = payload;
    const idx = state.returns.items.findIndex((r) => r.id === payload.id);
    if (idx >= 0) {
        state.returns.items[idx] = { ...state.returns.items[idx], ...payload } as ReturnOrderListItem;
    }
};

export const returnSlice = createSlice({
    name: "salesReturns",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder
            .addCase(fetchReturns.pending, (state) => applyLoading(state.returns))
            .addCase(fetchReturns.fulfilled, (state, action) => applyPaginated<ReturnOrder, ReturnOrderListItem>(state.returns, action))
            .addCase(fetchReturns.rejected, (state, action) => applyError(state.returns, action.error.message ?? "Failed to fetch returns"))

            .addCase(fetchReturn.pending, (state) => applyLoading(state.returnDetail))
            .addCase(fetchReturn.fulfilled, (state, action) => applyDetail(state.returnDetail, action))
            .addCase(fetchReturn.rejected, (state, action) => applyError(state.returnDetail, action.error.message ?? "Failed to fetch return"))

            .addCase(createReturn.fulfilled, (state, action) => applyReturnMutation(state, action.payload))
            .addCase(updateReturnLines.fulfilled, (state, action) => applyReturnMutation(state, action.payload))
            .addCase(submitReturn.fulfilled, (state, action) => applyReturnMutation(state, action.payload))
            .addCase(approveReturn.fulfilled, (state, action) => applyReturnMutation(state, action.payload))
            .addCase(rejectReturn.fulfilled, (state, action) => applyReturnMutation(state, action.payload))
            .addCase(receiveReturn.fulfilled, (state, action) => applyReturnMutation(state, action.payload))
            .addCase(recordReturnLineReceived.fulfilled, (state, action) => applyReturnMutation(state, action.payload))
            .addCase(completeReturnInspection.fulfilled, (state, action) => applyReturnMutation(state, action.payload))
            .addCase(setReturnLineDisposition.fulfilled, (state, action) => applyReturnMutation(state, action.payload))
            .addCase(setReturnBulkDisposition.fulfilled, (state, action) => applyReturnMutation(state, action.payload))
            .addCase(restockReturn.fulfilled, (state, action) => applyReturnMutation(state, action.payload))
            .addCase(writeOffReturn.fulfilled, (state, action) => applyReturnMutation(state, action.payload))
            .addCase(cancelReturn.fulfilled, (state, action) => applyReturnMutation(state, action.payload))
            .addCase(reverseReturn.fulfilled, (state, action) => applyReturnMutation(state, action.payload))

            .addCase(fetchReturnReasons.pending, (state) => applyLoading(state.returnReasons))
            .addCase(fetchReturnReasons.fulfilled, (state, action) => applyDetail(state.returnReasons, action))
            .addCase(fetchReturnReasons.rejected, (state, action) => applyError(state.returnReasons, action.error.message ?? "Failed to fetch return reasons"));
    },
});

export default returnSlice.reducer;