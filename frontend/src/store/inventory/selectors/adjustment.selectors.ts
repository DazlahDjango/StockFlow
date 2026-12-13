import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { AdjustmentStatus } from "@/types/inventory";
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

const selectAdjustmentListState = (state: RootState) => state.inventory.adjustments.list;
const selectAdjustmentDetailState = (state: RootState) => state.inventory.adjustments.detail;
const selectAdjustmentMutationState = (state: RootState) => state.inventory.adjustments.mutation;

export const selectAdjustments = (state: RootState) => selectListItems(selectAdjustmentListState(state));
export const selectAdjustmentListLoading = (state: RootState) => selectListLoading(selectAdjustmentListState(state));
export const selectAdjustmentListError = (state: RootState) => selectListError(selectAdjustmentListState(state));
export const selectAdjustmentListCount = (state: RootState) => selectListCount(selectAdjustmentListState(state));
export const selectAdjustmentListPage = (state: RootState) => selectListPage(selectAdjustmentListState(state));
export const selectAdjustmentListPageSize = (state: RootState) => selectListPageSize(selectAdjustmentListState(state));
export const selectAdjustmentListTotalPages = (state: RootState) => selectListTotalPages(selectAdjustmentListState(state));
export const selectAdjustmentListHasNext = (state: RootState) => selectListHasNext(selectAdjustmentListState(state));
export const selectAdjustmentListHasPrevious = (state: RootState) => selectListHasPrevious(selectAdjustmentListState(state));
export const selectAdjustmentListIsEmpty = (state: RootState) => selectListIsEmpty(selectAdjustmentListState(state));
export const selectAdjustmentListMeta = (state: RootState) => selectListMeta(selectAdjustmentListState(state));

export const selectAdjustmentDetail = (state: RootState) => selectDetailItem(selectAdjustmentDetailState(state));
export const selectAdjustmentDetailLoading = (state: RootState) => selectDetailLoading(selectAdjustmentDetailState(state));
export const selectAdjustmentDetailError = (state: RootState) => selectDetailError(selectAdjustmentDetailState(state));

export const selectAdjustmentMutationLoading = (state: RootState) => selectMutationLoading(selectAdjustmentMutationState(state));
export const selectAdjustmentMutationError = (state: RootState) => selectMutationError(selectAdjustmentMutationState(state));
export const selectAdjustmentMutationLastCompletedAt = (state: RootState) => selectMutationLastCompletedAt(selectAdjustmentMutationState(state));

export const selectAdjustmentById = (state: RootState, id: string) => selectById(selectAdjustments(state), id);

export const selectAdjustmentsByStatus = createSelector(
    [selectAdjustments, (_state: RootState, status: AdjustmentStatus) => status],
    (items, status) => items.filter((item) => item.status === status),
);

export const selectDraftAdjustments = createSelector(selectAdjustments, (items) => items.filter((item) => item.status === "draft"));
export const selectPendingApprovalAdjustments = createSelector(selectAdjustments, (items) => items.filter((item) => item.status === "pending_approval"));
export const selectApprovedAdjustments = createSelector(selectAdjustments, (items) => items.filter((item) => item.status === "approved"));
export const selectPostedAdjustments = createSelector(selectAdjustments, (items) => items.filter((item) => item.status === "posted"));
export const selectRejectedAdjustments = createSelector(selectAdjustments, (items) => items.filter((item) => item.status === "rejected"));
export const selectCancelledAdjustments = createSelector(selectAdjustments, (items) => items.filter((item) => item.status === "cancelled"));

export const selectAdjustmentLineCount = createSelector(selectAdjustmentDetail, (detail) => detail?.lines.length ?? 0);
export const selectAdjustmentTotalQuantity = createSelector(selectAdjustmentDetail, (detail) => {
    if (!detail) return "0.0000";
    return detail.lines.reduce((acc, line) => acc + Number(line.quantity || 0), 0).toFixed(4);
});