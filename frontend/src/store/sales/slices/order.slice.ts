// frontend/src/store/sales/order.slice.ts

import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { orderService } from "@/services/sales";
import type {
    SalesOrder,
    SalesOrderAllowedTransitions,
    SalesOrderCancelPayload,
    SalesOrderConfirmPayload,
    SalesOrderCreatePayload,
    SalesOrderExportResponse,
    SalesOrderFilters,
    SalesOrderHoldPayload,
    SalesOrderLine,
    SalesOrderLineCreatePayload,
    SalesOrderLineListItem,
    SalesOrderLineReorderPayload,
    SalesOrderLineUpdatePayload,
    SalesOrderListItem,
    SalesOrderPendingAvailabilityRow,
    SalesOrderUpdatePayload,
} from "@/types/sales";
import type { SalesEntityState, SalesDetailState } from "../types";
import { applyDetail, applyError, applyLoading, applyPaginated, emptyDetailState, emptyEntityState, type PaginatedPayload } from "./shared";

export const fetchOrders = createAsyncThunk<PaginatedPayload<SalesOrderListItem>, { tenantSlug: string; filters?: SalesOrderFilters }>(
    "sales/orders/fetchList",
    async ({ tenantSlug, filters }) => orderService.list(tenantSlug, filters ?? {}),
);

export const fetchOrder = createAsyncThunk<SalesOrder, { tenantSlug: string; orderId: string }>(
    "sales/orders/fetchDetail",
    async ({ tenantSlug, orderId }) => orderService.get(tenantSlug, orderId),
);

export const createOrder = createAsyncThunk<SalesOrder, { tenantSlug: string; payload: SalesOrderCreatePayload }>(
    "sales/orders/create",
    async ({ tenantSlug, payload }) => orderService.create(tenantSlug, payload),
);

export const updateOrder = createAsyncThunk<SalesOrder, { tenantSlug: string; orderId: string; payload: SalesOrderUpdatePayload }>(
    "sales/orders/update",
    async ({ tenantSlug, orderId, payload }) => orderService.update(tenantSlug, orderId, payload),
);

export const deleteOrder = createAsyncThunk<void, { tenantSlug: string; orderId: string; payload: SalesOrderCancelPayload }>(
    "sales/orders/delete",
    async ({ tenantSlug, orderId, payload }) => orderService.remove(tenantSlug, orderId, payload),
);

export const confirmOrder = createAsyncThunk<SalesOrder, { tenantSlug: string; orderId: string; payload?: SalesOrderConfirmPayload }>(
    "sales/orders/confirm",
    async ({ tenantSlug, orderId, payload }) => orderService.confirm(tenantSlug, orderId, payload ?? {}),
);

export const holdOrder = createAsyncThunk<SalesOrder, { tenantSlug: string; orderId: string; payload?: SalesOrderHoldPayload }>(
    "sales/orders/hold",
    async ({ tenantSlug, orderId, payload }) => orderService.hold(tenantSlug, orderId, payload ?? {}),
);

export const releaseOrder = createAsyncThunk<SalesOrder, { tenantSlug: string; orderId: string }>(
    "sales/orders/release",
    async ({ tenantSlug, orderId }) => orderService.release(tenantSlug, orderId),
);

export const cancelOrder = createAsyncThunk<SalesOrder, { tenantSlug: string; orderId: string; payload: SalesOrderCancelPayload }>(
    "sales/orders/cancel",
    async ({ tenantSlug, orderId, payload }) => orderService.cancel(tenantSlug, orderId, payload),
);

export const fetchOrderPendingAvailability = createAsyncThunk<SalesOrderPendingAvailabilityRow[], { tenantSlug: string; orderId: string }>(
    "sales/orders/pendingAvailability",
    async ({ tenantSlug, orderId }) => orderService.pendingAvailability(tenantSlug, orderId),
);

export const fetchOrderAllowedTransitions = createAsyncThunk<SalesOrderAllowedTransitions, { tenantSlug: string; orderId: string }>(
    "sales/orders/allowedTransitions",
    async ({ tenantSlug, orderId }) => orderService.allowedTransitions(tenantSlug, orderId),
);

export const exportOrders = createAsyncThunk<SalesOrderExportResponse, { tenantSlug: string; filters?: SalesOrderFilters }>(
    "sales/orders/export",
    async ({ tenantSlug, filters }) => orderService.export(tenantSlug, filters ?? {}),
);

export const fetchOrderLines = createAsyncThunk<PaginatedPayload<SalesOrderLineListItem>, { tenantSlug: string; orderId: string }>(
    "sales/orderLines/fetchList",
    async ({ tenantSlug, orderId }) => orderService.listLines(tenantSlug, orderId),
);

export const fetchOrderLine = createAsyncThunk<SalesOrderLine, { tenantSlug: string; lineId: string }>(
    "sales/orderLines/fetchDetail",
    async ({ tenantSlug, lineId }) => orderService.getLine(tenantSlug, lineId),
);

export const createOrderLine = createAsyncThunk<SalesOrderLine, { tenantSlug: string; orderId: string; payload: SalesOrderLineCreatePayload }>(
    "sales/orderLines/create",
    async ({ tenantSlug, orderId, payload }) => orderService.createLine(tenantSlug, orderId, payload),
);

export const updateOrderLine = createAsyncThunk<SalesOrderLine, { tenantSlug: string; lineId: string; payload: SalesOrderLineUpdatePayload }>(
    "sales/orderLines/update",
    async ({ tenantSlug, lineId, payload }) => orderService.updateLine(tenantSlug, lineId, payload),
);

export const deleteOrderLine = createAsyncThunk<void, { tenantSlug: string; lineId: string }>(
    "sales/orderLines/delete",
    async ({ tenantSlug, lineId }) => orderService.removeLine(tenantSlug, lineId),
);

export const reorderOrderLines = createAsyncThunk<SalesOrderLineListItem[], { tenantSlug: string; payload: SalesOrderLineReorderPayload }>(
    "sales/orderLines/reorder",
    async ({ tenantSlug, payload }) => orderService.reorderLines(tenantSlug, payload),
);

interface OrderSliceState {
    orders: SalesEntityState<SalesOrder, SalesOrderListItem>;
    orderDetail: SalesDetailState<SalesOrder>;
    orderLines: SalesEntityState<SalesOrderLine, SalesOrderLineListItem>;
    orderPendingAvailability: SalesDetailState<SalesOrderPendingAvailabilityRow[]>;
    orderAllowedTransitions: SalesDetailState<SalesOrderAllowedTransitions>;
    orderExport: SalesDetailState<SalesOrderExportResponse>;
}

const initialState: OrderSliceState = {
    orders: emptyEntityState<SalesOrder, SalesOrderListItem>(),
    orderDetail: emptyDetailState<SalesOrder>(),
    orderLines: emptyEntityState<SalesOrderLine, SalesOrderLineListItem>(),
    orderPendingAvailability: emptyDetailState<SalesOrderPendingAvailabilityRow[]>(),
    orderAllowedTransitions: emptyDetailState<SalesOrderAllowedTransitions>(),
    orderExport: emptyDetailState<SalesOrderExportResponse>(),
};

export const orderSlice = createSlice({
    name: "salesOrders",
    initialState,
    reducers: {
        setOrderFilters: (state, action: PayloadAction<Record<string, unknown>>) => {
            state.orders.filters = action.payload;
        },
        clearOrderDetail: (state) => {
            state.orderDetail = emptyDetailState<SalesOrder>();
            state.orderLines = emptyEntityState<SalesOrderLine, SalesOrderLineListItem>();
            state.orderPendingAvailability = emptyDetailState<SalesOrderPendingAvailabilityRow[]>();
            state.orderAllowedTransitions = emptyDetailState<SalesOrderAllowedTransitions>();
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchOrders.pending, (state) => applyLoading(state.orders))
            .addCase(fetchOrders.fulfilled, (state, action) => applyPaginated<SalesOrder, SalesOrderListItem>(state.orders, action))
            .addCase(fetchOrders.rejected, (state, action) => applyError(state.orders, action.error.message ?? "Failed to fetch orders"))

            .addCase(fetchOrder.pending, (state) => applyLoading(state.orderDetail))
            .addCase(fetchOrder.fulfilled, (state, action) => applyDetail(state.orderDetail, action))
            .addCase(fetchOrder.rejected, (state, action) => applyError(state.orderDetail, action.error.message ?? "Failed to fetch order"))

            .addCase(createOrder.fulfilled, (state, action) => {
                state.orderDetail.data = action.payload;
                state.orderDetail.lastUpdated = Date.now();
            })
            .addCase(updateOrder.fulfilled, (state, action) => {
                state.orderDetail.data = action.payload;
                state.orderDetail.lastUpdated = Date.now();
            })
            .addCase(confirmOrder.fulfilled, (state, action) => {
                state.orderDetail.data = action.payload;
                state.orderDetail.lastUpdated = Date.now();
            })
            .addCase(holdOrder.fulfilled, (state, action) => {
                state.orderDetail.data = action.payload;
                state.orderDetail.lastUpdated = Date.now();
            })
            .addCase(releaseOrder.fulfilled, (state, action) => {
                state.orderDetail.data = action.payload;
                state.orderDetail.lastUpdated = Date.now();
            })
            .addCase(cancelOrder.fulfilled, (state, action) => {
                state.orderDetail.data = action.payload;
                state.orderDetail.lastUpdated = Date.now();
            })
            .addCase(deleteOrder.fulfilled, (state, action) => {
                state.orders.items = state.orders.items.filter((o) => o.id !== action.meta.arg.orderId);
                state.orderDetail.data = null;
            })

            .addCase(fetchOrderLines.pending, (state) => applyLoading(state.orderLines))
            .addCase(fetchOrderLines.fulfilled, (state, action) => applyPaginated<SalesOrderLine, SalesOrderLineListItem>(state.orderLines, action))
            .addCase(fetchOrderLines.rejected, (state, action) => applyError(state.orderLines, action.error.message ?? "Failed to fetch order lines"))

            .addCase(createOrderLine.fulfilled, (state, action) => {
                state.orderLines.byId[action.payload.id] = action.payload;
            })
            .addCase(updateOrderLine.fulfilled, (state, action) => {
                state.orderLines.byId[action.payload.id] = action.payload;
            })
            .addCase(deleteOrderLine.fulfilled, (state, action) => {
                state.orderLines.items = state.orderLines.items.filter((l) => l.id !== action.meta.arg.lineId);
                delete state.orderLines.byId[action.meta.arg.lineId];
            })
            .addCase(reorderOrderLines.fulfilled, (state, action) => {
                state.orderLines.items = action.payload;
            })

            .addCase(fetchOrderPendingAvailability.pending, (state) => applyLoading(state.orderPendingAvailability))
            .addCase(fetchOrderPendingAvailability.fulfilled, (state, action) => applyDetail(state.orderPendingAvailability, action))
            .addCase(fetchOrderPendingAvailability.rejected, (state, action) => applyError(state.orderPendingAvailability, action.error.message ?? "Failed to fetch pending availability"))

            .addCase(fetchOrderAllowedTransitions.pending, (state) => applyLoading(state.orderAllowedTransitions))
            .addCase(fetchOrderAllowedTransitions.fulfilled, (state, action) => applyDetail(state.orderAllowedTransitions, action))
            .addCase(fetchOrderAllowedTransitions.rejected, (state, action) => applyError(state.orderAllowedTransitions, action.error.message ?? "Failed to fetch allowed transitions"))

            .addCase(exportOrders.pending, (state) => applyLoading(state.orderExport))
            .addCase(exportOrders.fulfilled, (state, action) => applyDetail(state.orderExport, action))
            .addCase(exportOrders.rejected, (state, action) => applyError(state.orderExport, action.error.message ?? "Failed to export orders"));
    },
});

export const { setOrderFilters, clearOrderDetail } = orderSlice.actions;
export default orderSlice.reducer;