import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { MovementType } from "@/types/inventory";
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

const selectReasonListState = (state: RootState) => state.inventory.reasons.list;
const selectReasonDetailState = (state: RootState) => state.inventory.reasons.detail;
const selectReasonMutationState = (state: RootState) => state.inventory.reasons.mutation;

export const selectReasons = (state: RootState) => selectListItems(selectReasonListState(state));
export const selectReasonListLoading = (state: RootState) => selectListLoading(selectReasonListState(state));
export const selectReasonListError = (state: RootState) => selectListError(selectReasonListState(state));
export const selectReasonListCount = (state: RootState) => selectListCount(selectReasonListState(state));
export const selectReasonListPage = (state: RootState) => selectListPage(selectReasonListState(state));
export const selectReasonListPageSize = (state: RootState) => selectListPageSize(selectReasonListState(state));
export const selectReasonListTotalPages = (state: RootState) => selectListTotalPages(selectReasonListState(state));
export const selectReasonListHasNext = (state: RootState) => selectListHasNext(selectReasonListState(state));
export const selectReasonListHasPrevious = (state: RootState) => selectListHasPrevious(selectReasonListState(state));
export const selectReasonListIsEmpty = (state: RootState) => selectListIsEmpty(selectReasonListState(state));
export const selectReasonListMeta = (state: RootState) => selectListMeta(selectReasonListState(state));

export const selectReasonDetail = (state: RootState) => selectDetailItem(selectReasonDetailState(state));
export const selectReasonDetailLoading = (state: RootState) => selectDetailLoading(selectReasonDetailState(state));
export const selectReasonDetailError = (state: RootState) => selectDetailError(selectReasonDetailState(state));

export const selectReasonMutationLoading = (state: RootState) => selectMutationLoading(selectReasonMutationState(state));
export const selectReasonMutationError = (state: RootState) => selectMutationError(selectReasonMutationState(state));
export const selectReasonMutationLastCompletedAt = (state: RootState) => selectMutationLastCompletedAt(selectReasonMutationState(state));

export const selectReasonById = (state: RootState, id: string) => selectById(selectReasons(state), id);

export const selectReasonsByMovementType = createSelector(
    [selectReasons, (_state: RootState, type: MovementType) => type],
    (items, type) => items.filter((item) => item.movement_type === type),
);

export const selectActiveReasons = createSelector(selectReasons, (items) => items.filter((item) => item.is_active));
export const selectSystemReasons = createSelector(selectReasons, (items) => items.filter((item) => item.is_system));
export const selectCustomReasons = createSelector(selectReasons, (items) => items.filter((item) => !item.is_system));