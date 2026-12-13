import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { CountStatus } from "@/types/inventory";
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

const selectCountListState = (state: RootState) => state.inventory.counts.list;
const selectCountDetailState = (state: RootState) => state.inventory.counts.detail;
const selectCountMutationState = (state: RootState) => state.inventory.counts.mutation;
const selectCountVarianceState = (state: RootState) => state.inventory.counts.variance;

export const selectCounts = (state: RootState) => selectListItems(selectCountListState(state));
export const selectCountListLoading = (state: RootState) => selectListLoading(selectCountListState(state));
export const selectCountListError = (state: RootState) => selectListError(selectCountListState(state));
export const selectCountListCount = (state: RootState) => selectListCount(selectCountListState(state));
export const selectCountListPage = (state: RootState) => selectListPage(selectCountListState(state));
export const selectCountListPageSize = (state: RootState) => selectListPageSize(selectCountListState(state));
export const selectCountListTotalPages = (state: RootState) => selectListTotalPages(selectCountListState(state));
export const selectCountListHasNext = (state: RootState) => selectListHasNext(selectCountListState(state));
export const selectCountListHasPrevious = (state: RootState) => selectListHasPrevious(selectCountListState(state));
export const selectCountListIsEmpty = (state: RootState) => selectListIsEmpty(selectCountListState(state));
export const selectCountListMeta = (state: RootState) => selectListMeta(selectCountListState(state));

export const selectCountDetail = (state: RootState) => selectDetailItem(selectCountDetailState(state));
export const selectCountDetailLoading = (state: RootState) => selectDetailLoading(selectCountDetailState(state));
export const selectCountDetailError = (state: RootState) => selectDetailError(selectCountDetailState(state));

export const selectCountVarianceReport = (state: RootState) => selectDetailItem(selectCountVarianceState(state));
export const selectCountVarianceLoading = (state: RootState) => selectDetailLoading(selectCountVarianceState(state));
export const selectCountVarianceError = (state: RootState) => selectDetailError(selectCountVarianceState(state));

export const selectCountMutationLoading = (state: RootState) => selectMutationLoading(selectCountMutationState(state));
export const selectCountMutationError = (state: RootState) => selectMutationError(selectCountMutationState(state));
export const selectCountMutationLastCompletedAt = (state: RootState) => selectMutationLastCompletedAt(selectCountMutationState(state));

export const selectCountById = (state: RootState, id: string) => selectById(selectCounts(state), id);

export const selectCountsByStatus = createSelector(
    [selectCounts, (_state: RootState, status: CountStatus) => status],
    (items, status) => items.filter((item) => item.status === status),
);

export const selectOpenCounts = createSelector(selectCounts, (items) => items.filter((item) => item.status === "open"));
export const selectSubmittedCounts = createSelector(selectCounts, (items) => items.filter((item) => item.status === "submitted"));
export const selectReviewedCounts = createSelector(selectCounts, (items) => items.filter((item) => item.status === "reviewed"));
export const selectPostedCounts = createSelector(selectCounts, (items) => items.filter((item) => item.status === "posted"));
export const selectCancelledCounts = createSelector(selectCounts, (items) => items.filter((item) => item.status === "cancelled"));

export const selectCountLineCount = createSelector(selectCountDetail, (detail) => detail?.lines.length ?? 0);
export const selectCountLinesWithVariance = createSelector(selectCountDetail, (detail) => {
    if (!detail) return [];
    return detail.lines.filter((line) => Number(line.variance) !== 0);
});