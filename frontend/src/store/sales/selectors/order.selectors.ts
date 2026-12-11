// frontend/src/store/sales/selectors/order.selectors.ts

import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { SalesOrderListItem, SalesOrderLineListItem } from "@/types/sales";
import { isTerminalOrderStatus } from "@/utils/sales";
import * as base from "./base.selectors";

export const selectOrderState = (state: RootState) => state.sales.orders.orders;
export const selectOrderDetailState = (state: RootState) => state.sales.orders.orderDetail;
export const selectOrderLineState = (state: RootState) => state.sales.orders.orderLines;
export const selectOrderPendingAvailabilityState = (state: RootState) => state.sales.orders.orderPendingAvailability;
export const selectOrderAllowedTransitionsState = (state: RootState) => state.sales.orders.orderAllowedTransitions;
export const selectOrderExportState = (state: RootState) => state.sales.orders.orderExport;

export const selectOrders = (state: RootState) => base.selectItems(selectOrderState(state));
export const selectOrderMeta = (state: RootState) => base.selectMeta(selectOrderState(state));
export const selectOrdersLoading = (state: RootState) => base.selectLoading(selectOrderState(state));
export const selectOrdersError = (state: RootState) => base.selectError(selectOrderState(state));
export const selectOrderFilters = (state: RootState) => base.selectFilters(selectOrderState(state));
export const selectOrderById = (state: RootState, id: string) => base.selectById(selectOrderState(state), id);

export const selectOrderDetail = (state: RootState) => base.selectEntity(selectOrderDetailState(state));
export const selectOrderDetailLoading = (state: RootState) => base.selectLoading(selectOrderDetailState(state));
export const selectOrderDetailError = (state: RootState) => base.selectError(selectOrderDetailState(state));

export const selectOrderLines = (state: RootState) => base.selectItems(selectOrderLineState(state));
export const selectOrderLineById = (state: RootState, id: string) => base.selectById(selectOrderLineState(state), id);

export const selectOrderPendingAvailability = (state: RootState) => base.selectEntity(selectOrderPendingAvailabilityState(state));
export const selectOrderAllowedTransitions = (state: RootState) => base.selectEntity(selectOrderAllowedTransitionsState(state));
export const selectOrderExportData = (state: RootState) => base.selectEntity(selectOrderExportState(state));

export const selectOpenOrders = createSelector([selectOrders], (orders: SalesOrderListItem[]) =>
    orders.filter((o) => !isTerminalOrderStatus(o.status) && o.status !== "on_hold"),
);

export const selectOrdersPendingApproval = createSelector([selectOrders], (orders: SalesOrderListItem[]) =>
    orders.filter((o) => o.status === "pending_approval"),
);

export const selectOrdersOnHold = createSelector([selectOrders], (orders: SalesOrderListItem[]) =>
    orders.filter((o) => o.status === "on_hold"),
);

export const selectOrderLinesRequiringAction = createSelector([selectOrderLines], (lines: SalesOrderLineListItem[]) =>
    lines.filter((l) => ["pending", "partially_reserved", "backordered"].includes(l.status)),
);