import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { ApprovalStatus, ApprovalTargetType } from "@/types/procurement";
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

const selectApprovalListState = (state: RootState) => state.procurement.approvals.list;
const selectApprovalDetailState = (state: RootState) => state.procurement.approvals.detail;
const selectApprovalMutationState = (state: RootState) => state.procurement.approvals.mutation;

export const selectApprovals = (state: RootState) => selectListItems(selectApprovalListState(state));
export const selectApprovalListLoading = (state: RootState) => selectListLoading(selectApprovalListState(state));
export const selectApprovalListError = (state: RootState) => selectListError(selectApprovalListState(state));
export const selectApprovalListCount = (state: RootState) => selectListCount(selectApprovalListState(state));
export const selectApprovalListPage = (state: RootState) => selectListPage(selectApprovalListState(state));
export const selectApprovalListPageSize = (state: RootState) => selectListPageSize(selectApprovalListState(state));
export const selectApprovalListTotalPages = (state: RootState) => selectListTotalPages(selectApprovalListState(state));
export const selectApprovalListHasNext = (state: RootState) => selectListHasNext(selectApprovalListState(state));
export const selectApprovalListHasPrevious = (state: RootState) => selectListHasPrevious(selectApprovalListState(state));
export const selectApprovalListIsEmpty = (state: RootState) => selectListIsEmpty(selectApprovalListState(state));
export const selectApprovalListMeta = (state: RootState) => selectListMeta(selectApprovalListState(state));

export const selectApprovalDetail = (state: RootState) => selectDetailItem(selectApprovalDetailState(state));
export const selectApprovalDetailLoading = (state: RootState) => selectDetailLoading(selectApprovalDetailState(state));
export const selectApprovalDetailError = (state: RootState) => selectDetailError(selectApprovalDetailState(state));

export const selectApprovalMutationLoading = (state: RootState) => selectMutationLoading(selectApprovalMutationState(state));
export const selectApprovalMutationError = (state: RootState) => selectMutationError(selectApprovalMutationState(state));
export const selectApprovalMutationLastCompletedAt = (state: RootState) => selectMutationLastCompletedAt(selectApprovalMutationState(state));

export const selectApprovalById = (state: RootState, id: string) => selectById(selectApprovals(state), id);

export const selectApprovalsByStatus = createSelector(
    [selectApprovals, (_state: RootState, status: ApprovalStatus) => status],
    (items, status) => items.filter((item) => item.status === status),
);

export const selectApprovalsByTargetType = createSelector(
    [selectApprovals, (_state: RootState, targetType: ApprovalTargetType) => targetType],
    (items, targetType) => items.filter((item) => item.target_type === targetType),
);

export const selectApprovalsForTarget = createSelector(
    [selectApprovals, (_state: RootState, targetType: ApprovalTargetType, targetId: string) => ({ targetType, targetId })],
    (items, args) => items.filter((item) => item.target_type === args.targetType && item.target_id === args.targetId),
);

export const selectPendingApprovals = createSelector(selectApprovals, (items) => items.filter((item) => item.status === "pending"));

export const selectPendingApprovalsForTarget = createSelector(
    [selectPendingApprovals, (_state: RootState, targetType: ApprovalTargetType, targetId: string) => ({ targetType, targetId })],
    (items, args) => items.filter((item) => item.target_type === args.targetType && item.target_id === args.targetId),
);

export const selectOverdueApprovals = createSelector(
    [selectPendingApprovals, (_state: RootState, now: string) => now],
    (items, now) => {
        const nowMs = new Date(now).getTime();
        return items.filter((item) => {
            if (!item.due_at) {
                return false;
            }
            return new Date(item.due_at).getTime() < nowMs;
        });
    },
);

export const selectApprovalQueueSummary = createSelector(selectApprovals, (items) => {
    const pending = items.filter((item) => item.status === "pending").length;
    const approved = items.filter((item) => item.status === "approved").length;
    const rejected = items.filter((item) => item.status === "rejected").length;
    return { pending, approved, rejected, total: items.length };
});