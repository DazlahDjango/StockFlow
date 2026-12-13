import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { TransferStatus } from "@/types/inventory";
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

const selectTransferListState = (state: RootState) => state.inventory.transfers.list;
const selectTransferDetailState = (state: RootState) => state.inventory.transfers.detail;
const selectTransferMutationState = (state: RootState) => state.inventory.transfers.mutation;

export const selectTransfers = (state: RootState) => selectListItems(selectTransferListState(state));
export const selectTransferListLoading = (state: RootState) => selectListLoading(selectTransferListState(state));
export const selectTransferListError = (state: RootState) => selectListError(selectTransferListState(state));
export const selectTransferListCount = (state: RootState) => selectListCount(selectTransferListState(state));
export const selectTransferListPage = (state: RootState) => selectListPage(selectTransferListState(state));
export const selectTransferListPageSize = (state: RootState) => selectListPageSize(selectTransferListState(state));
export const selectTransferListTotalPages = (state: RootState) => selectListTotalPages(selectTransferListState(state));
export const selectTransferListHasNext = (state: RootState) => selectListHasNext(selectTransferListState(state));
export const selectTransferListHasPrevious = (state: RootState) => selectListHasPrevious(selectTransferListState(state));
export const selectTransferListIsEmpty = (state: RootState) => selectListIsEmpty(selectTransferListState(state));
export const selectTransferListMeta = (state: RootState) => selectListMeta(selectTransferListState(state));

export const selectTransferDetail = (state: RootState) => selectDetailItem(selectTransferDetailState(state));
export const selectTransferDetailLoading = (state: RootState) => selectDetailLoading(selectTransferDetailState(state));
export const selectTransferDetailError = (state: RootState) => selectDetailError(selectTransferDetailState(state));

export const selectTransferMutationLoading = (state: RootState) => selectMutationLoading(selectTransferMutationState(state));
export const selectTransferMutationError = (state: RootState) => selectMutationError(selectTransferMutationState(state));
export const selectTransferMutationLastCompletedAt = (state: RootState) => selectMutationLastCompletedAt(selectTransferMutationState(state));

export const selectTransferById = (state: RootState, id: string) => selectById(selectTransfers(state), id);

export const selectTransfersByStatus = createSelector(
    [selectTransfers, (_state: RootState, status: TransferStatus) => status],
    (items, status) => items.filter((item) => item.status === status),
);

export const selectDraftTransfers = createSelector(selectTransfers, (items) => items.filter((item) => item.status === "draft"));
export const selectPendingTransfers = createSelector(selectTransfers, (items) => items.filter((item) => item.status === "pending"));
export const selectApprovedTransfers = createSelector(selectTransfers, (items) => items.filter((item) => item.status === "approved"));
export const selectInTransitTransfers = createSelector(selectTransfers, (items) => items.filter((item) => item.status === "in_transit"));
export const selectCompletedTransfers = createSelector(selectTransfers, (items) => items.filter((item) => item.status === "completed"));
export const selectCancelledTransfers = createSelector(selectTransfers, (items) => items.filter((item) => item.status === "cancelled"));

export const selectTransferLineCount = createSelector(selectTransferDetail, (detail) => detail?.lines.length ?? 0);
export const selectTransferTotalQuantity = createSelector(selectTransferDetail, (detail) => {
    if (!detail) return "0.0000";
    return detail.lines.reduce((acc, line) => acc + Number(line.quantity || 0), 0).toFixed(4);
});