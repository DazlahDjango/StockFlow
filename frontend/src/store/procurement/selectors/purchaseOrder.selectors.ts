import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { ProcurementPriority, PurchaseOrderStatus } from "@/types/procurement";
import {
    selectById,
    selectDetailError,
    selectDetailItem,
    selectDetailLoading,
    selectListCount,
    selectListError,
    selectListHasNext,
    selectListHasPrevious,
    selectListIsEmpty,
    selectListItems,
    selectListLoading,
    selectListMeta,
    selectListPage,
    selectListPageSize,
    selectListTotalPages,
    selectMutationError,
    selectMutationLastCompletedAt,
    selectMutationLoading,
} from "./base.selectors";

const selectPurchaseOrderListState = (state: RootState) => state.procurement.purchaseOrders.list;
const selectPurchaseOrderDetailState = (state: RootState) => state.procurement.purchaseOrders.detail;
const selectPurchaseOrderMutationState = (state: RootState) => state.procurement.purchaseOrders.mutation;

export const selectPurchaseOrders = (state: RootState) => selectListItems(selectPurchaseOrderListState(state));
export const selectPurchaseOrderListLoading = (state: RootState) => selectListLoading(selectPurchaseOrderListState(state));
export const selectPurchaseOrderListError = (state: RootState) => selectListError(selectPurchaseOrderListState(state));
export const selectPurchaseOrderListCount = (state: RootState) => selectListCount(selectPurchaseOrderListState(state));
export const selectPurchaseOrderListPage = (state: RootState) => selectListPage(selectPurchaseOrderListState(state));
export const selectPurchaseOrderListPageSize = (state: RootState) => selectListPageSize(selectPurchaseOrderListState(state));
export const selectPurchaseOrderListTotalPages = (state: RootState) => selectListTotalPages(selectPurchaseOrderListState(state));
export const selectPurchaseOrderListHasNext = (state: RootState) => selectListHasNext(selectPurchaseOrderListState(state));
export const selectPurchaseOrderListHasPrevious = (state: RootState) => selectListHasPrevious(selectPurchaseOrderListState(state));
export const selectPurchaseOrderListIsEmpty = (state: RootState) => selectListIsEmpty(selectPurchaseOrderListState(state));
export const selectPurchaseOrderListMeta = (state: RootState) => selectListMeta(selectPurchaseOrderListState(state));

export const selectPurchaseOrderDetail = (state: RootState) => selectDetailItem(selectPurchaseOrderDetailState(state));
export const selectPurchaseOrderDetailLoading = (state: RootState) => selectDetailLoading(selectPurchaseOrderDetailState(state));
export const selectPurchaseOrderDetailError = (state: RootState) => selectDetailError(selectPurchaseOrderDetailState(state));

export const selectPurchaseOrderMutationLoading = (state: RootState) => selectMutationLoading(selectPurchaseOrderMutationState(state));
export const selectPurchaseOrderMutationError = (state: RootState) => selectMutationError(selectPurchaseOrderMutationState(state));
export const selectPurchaseOrderMutationLastCompletedAt = (state: RootState) => selectMutationLastCompletedAt(selectPurchaseOrderMutationState(state));

export const selectPurchaseOrderById = (state: RootState, id: string) => selectById(selectPurchaseOrders(state), id);

export const selectPurchaseOrdersByStatus = createSelector(
    [selectPurchaseOrders, (_state: RootState, status: PurchaseOrderStatus) => status],
    (items, status) => items.filter((item) => item.status === status),
);

export const selectPurchaseOrdersByPriority = createSelector(
    [selectPurchaseOrders, (_state: RootState, priority: ProcurementPriority) => priority],
    (items, priority) => items.filter((item) => item.priority === priority),
);

export const selectDraftPurchaseOrders = createSelector(selectPurchaseOrders, (items) => items.filter((item) => item.status === "draft"));
export const selectPendingApprovalPurchaseOrders = createSelector(selectPurchaseOrders, (items) => items.filter((item) => item.status === "pending_approval"));
export const selectApprovedPurchaseOrders = createSelector(selectPurchaseOrders, (items) => items.filter((item) => item.status === "approved"));
export const selectOpenPurchaseOrders = createSelector(selectPurchaseOrders, (items) => items.filter((item) => item.status === "approved" || item.status === "partially_received"));
export const selectPartiallyReceivedPurchaseOrders = createSelector(selectPurchaseOrders, (items) => items.filter((item) => item.status === "partially_received"));
export const selectFullyReceivedPurchaseOrders = createSelector(selectPurchaseOrders, (items) => items.filter((item) => item.status === "fully_received"));

export const selectOverduePurchaseOrders = createSelector(
    [selectPurchaseOrders, (_state: RootState, today: string) => today],
    (items, today) => items.filter((item) => {
        if (!item.expected_delivery_date) {
            return false;
        }
        if (item.status !== "approved" && item.status !== "partially_received") {
            return false;
        }
        return item.expected_delivery_date < today;
    }),
);

export const selectPurchaseOrderLineCount = createSelector(selectPurchaseOrderDetail, (detail) => detail?.lines.length ?? 0);
export const selectPurchaseOrderOutstandingTotal = createSelector(selectPurchaseOrderDetail, (detail) => {
    if (!detail) {
        return "0.0000";
    }
    return detail.lines.reduce((acc, line) => acc + Number(line.outstanding_quantity || 0), 0).toFixed(4);
});
export const selectPurchaseOrderReceivedTotal = createSelector(selectPurchaseOrderDetail, (detail) => {
    if (!detail) {
        return "0.0000";
    }
    return detail.lines.reduce((acc, line) => acc + Number(line.received_quantity || 0), 0).toFixed(4);
});
export const selectPurchaseOrderOrderTotal = createSelector(selectPurchaseOrderDetail, (detail) => {
    if (!detail) {
        return "0.0000";
    }
    return detail.lines.reduce((acc, line) => acc + Number(line.line_total || 0), 0).toFixed(4);
});