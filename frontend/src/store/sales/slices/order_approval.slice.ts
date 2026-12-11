// frontend/src/store/sales/order_approval.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { orderApprovalService } from "@/services/sales";
import type { SalesOrder, SalesOrderApprovalDecisionPayload } from "@/types/sales";
import type { SalesAsyncState } from "../types";
import { applyError, applyLoading, emptyAsyncState } from "./shared";

export const fetchPendingApprovals = createAsyncThunk<SalesOrder[], { tenantSlug: string }>(
    "sales/orderApprovals/fetchPending",
    async ({ tenantSlug }) => orderApprovalService.pending(tenantSlug),
);

export const submitOrderForApproval = createAsyncThunk<SalesOrder, { tenantSlug: string; orderId: string }>(
    "sales/orderApprovals/submit",
    async ({ tenantSlug, orderId }) => orderApprovalService.submit(tenantSlug, orderId),
);

export const approveOrder = createAsyncThunk<SalesOrder, { tenantSlug: string; orderId: string; payload?: SalesOrderApprovalDecisionPayload }>(
    "sales/orderApprovals/approve",
    async ({ tenantSlug, orderId, payload }) => orderApprovalService.approve(tenantSlug, orderId, payload ?? { action: "approve" }),
);

export const rejectOrder = createAsyncThunk<SalesOrder, { tenantSlug: string; orderId: string; payload: SalesOrderApprovalDecisionPayload }>(
    "sales/orderApprovals/reject",
    async ({ tenantSlug, orderId, payload }) => orderApprovalService.reject(tenantSlug, orderId, payload),
);

export const escalateOrder = createAsyncThunk<SalesOrder, { tenantSlug: string; orderId: string; payload: SalesOrderApprovalDecisionPayload }>(
    "sales/orderApprovals/escalate",
    async ({ tenantSlug, orderId, payload }) => orderApprovalService.escalate(tenantSlug, orderId, payload),
);

export const withdrawOrderApproval = createAsyncThunk<SalesOrder, { tenantSlug: string; orderId: string; payload: SalesOrderApprovalDecisionPayload }>(
    "sales/orderApprovals/withdraw",
    async ({ tenantSlug, orderId, payload }) => orderApprovalService.withdraw(tenantSlug, orderId, payload),
);

interface OrderApprovalSliceState extends SalesAsyncState {
    items: SalesOrder[];
}

const initialState: OrderApprovalSliceState = {
    ...emptyAsyncState(),
    items: [],
};

export const orderApprovalSlice = createSlice({
    name: "salesOrderApprovals",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder
            .addCase(fetchPendingApprovals.pending, (state) => applyLoading(state))
            .addCase(fetchPendingApprovals.fulfilled, (state, action) => {
                state.loading = false;
                state.error = null;
                state.lastUpdated = Date.now();
                state.items = action.payload;
            })
            .addCase(fetchPendingApprovals.rejected, (state, action) => applyError(state, action.error.message ?? "Failed to fetch pending approvals"));
    },
});

export default orderApprovalSlice.reducer;