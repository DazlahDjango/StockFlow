import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { PurchaseRequestStatus } from "@/types/procurement";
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

const selectPurchaseRequestState = (state: RootState) => state.procurement.purchaseRequests;
const selectPurchaseRequestListState = (state: RootState) => state.procurement.purchaseRequests.list;
const selectPurchaseRequestDetailState = (state: RootState) => state.procurement.purchaseRequests.detail;
const selectPurchaseRequestMutationState = (state: RootState) => state.procurement.purchaseRequests.mutation;

export const selectPurchaseRequestStateRoot = selectPurchaseRequestState;

export const selectPurchaseRequests = (state: RootState) => selectListItems(selectPurchaseRequestListState(state));
export const selectPurchaseRequestLoading = (state: RootState) => selectListLoading(selectPurchaseRequestListState(state));
export const selectPurchaseRequestError = (state: RootState) => selectListError(selectPurchaseRequestListState(state));
export const selectPurchaseRequestCount = (state: RootState) => selectListCount(selectPurchaseRequestListState(state));
export const selectPurchaseRequestPage = (state: RootState) => selectListPage(selectPurchaseRequestListState(state));
export const selectPurchaseRequestPageSize = (state: RootState) => selectListPageSize(selectPurchaseRequestListState(state));
export const selectPurchaseRequestTotalPages = (state: RootState) => selectListTotalPages(selectPurchaseRequestListState(state));
export const selectPurchaseRequestHasNext = (state: RootState) => selectListHasNext(selectPurchaseRequestListState(state));
export const selectPurchaseRequestHasPrevious = (state: RootState) => selectListHasPrevious(selectPurchaseRequestListState(state));
export const selectPurchaseRequestIsEmpty = (state: RootState) => selectListIsEmpty(selectPurchaseRequestListState(state));
export const selectPurchaseRequestListMeta = (state: RootState) => selectListMeta(selectPurchaseRequestListState(state));

export const selectPurchaseRequestDetail = (state: RootState) => selectDetailItem(selectPurchaseRequestDetailState(state));
export const selectPurchaseRequestDetailLoading = (state: RootState) => selectDetailLoading(selectPurchaseRequestDetailState(state));
export const selectPurchaseRequestDetailError = (state: RootState) => selectDetailError(selectPurchaseRequestDetailState(state));

export const selectPurchaseRequestMutationLoading = (state: RootState) => selectMutationLoading(selectPurchaseRequestMutationState(state));
export const selectPurchaseRequestMutationError = (state: RootState) => selectMutationError(selectPurchaseRequestMutationState(state));
export const selectPurchaseRequestMutationLastCompletedAt = (state: RootState) => selectMutationLastCompletedAt(selectPurchaseRequestMutationState(state));

export const selectPurchaseRequestById = (state: RootState, id: string) => selectById(selectPurchaseRequests(state), id);

export const selectPurchaseRequestsByStatus = createSelector(
    [selectPurchaseRequests, (_state: RootState, status: PurchaseRequestStatus) => status],
    (items, status) => items.filter((item) => item.status === status),
);

export const selectDraftPurchaseRequests = createSelector(selectPurchaseRequests, (items) => items.filter((item) => item.status === "draft"));

export const selectSubmittedPurchaseRequests = createSelector(selectPurchaseRequests, (items) => items.filter((item) => item.status === "submitted"));

export const selectApprovedPurchaseRequests = createSelector(selectPurchaseRequests, (items) => items.filter((item) => item.status === "approved"));

export const selectConvertiblePurchaseRequests = createSelector(selectPurchaseRequests, (items) => items.filter((item) => item.status === "approved"));

export const selectPurchaseRequestLineCount = createSelector(selectPurchaseRequestDetail, (detail) => detail?.lines.length ?? 0);

export const selectPurchaseRequestTotalQuantity = createSelector(selectPurchaseRequestDetail, (detail) => {
    if (!detail) {
        return "0.0000";
    }
    return detail.lines.reduce((acc, line) => acc + Number(line.quantity || 0), 0).toFixed(4);
});

export const selectPurchaseRequestEstimatedTotal = createSelector(selectPurchaseRequestDetail, (detail) => {
    if (!detail) {
        return "0.0000";
    }
    return detail.lines.reduce((acc, line) => acc + Number(line.line_total || 0), 0).toFixed(4);
});