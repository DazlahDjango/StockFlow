import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { MovementDirection } from "@/types/inventory";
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
} from "./base.selectors";

const selectMovementListState = (state: RootState) => state.inventory.movements.list;
const selectMovementDetailState = (state: RootState) => state.inventory.movements.detail;
const selectMovementHistoryState = (state: RootState) => state.inventory.movements.history;
const selectMovementExplanationState = (state: RootState) => state.inventory.movements.explanation;

export const selectMovements = (state: RootState) => selectListItems(selectMovementListState(state));
export const selectMovementListLoading = (state: RootState) => selectListLoading(selectMovementListState(state));
export const selectMovementListError = (state: RootState) => selectListError(selectMovementListState(state));
export const selectMovementListCount = (state: RootState) => selectListCount(selectMovementListState(state));
export const selectMovementListPage = (state: RootState) => selectListPage(selectMovementListState(state));
export const selectMovementListPageSize = (state: RootState) => selectListPageSize(selectMovementListState(state));
export const selectMovementListTotalPages = (state: RootState) => selectListTotalPages(selectMovementListState(state));
export const selectMovementListHasNext = (state: RootState) => selectListHasNext(selectMovementListState(state));
export const selectMovementListHasPrevious = (state: RootState) => selectListHasPrevious(selectMovementListState(state));
export const selectMovementListIsEmpty = (state: RootState) => selectListIsEmpty(selectMovementListState(state));
export const selectMovementListMeta = (state: RootState) => selectListMeta(selectMovementListState(state));

export const selectMovementDetail = (state: RootState) => selectDetailItem(selectMovementDetailState(state));
export const selectMovementDetailLoading = (state: RootState) => selectDetailLoading(selectMovementDetailState(state));
export const selectMovementDetailError = (state: RootState) => selectDetailError(selectMovementDetailState(state));

export const selectMovementHistory = (state: RootState) => selectListItems(selectMovementHistoryState(state));
export const selectMovementHistoryLoading = (state: RootState) => selectListLoading(selectMovementHistoryState(state));
export const selectMovementHistoryError = (state: RootState) => selectListError(selectMovementHistoryState(state));
export const selectMovementHistoryEmpty = (state: RootState) => selectListIsEmpty(selectMovementHistoryState(state));

export const selectBalanceExplanation = (state: RootState) => selectDetailItem(selectMovementExplanationState(state));
export const selectBalanceExplanationLoading = (state: RootState) => selectDetailLoading(selectMovementExplanationState(state));
export const selectBalanceExplanationError = (state: RootState) => selectDetailError(selectMovementExplanationState(state));

export const selectMovementById = (state: RootState, id: string) => selectById(selectMovements(state), id);

export const selectMovementMutationLoading = (state: RootState) => state.inventory.movements.mutation.loading;
export const selectMovementMutationError = (state: RootState) => state.inventory.movements.mutation.error;
export const selectMovementMutationLastCompletedAt = (state: RootState) => state.inventory.movements.mutation.lastCompletedAt;

export const selectMovementsByDirection = createSelector(
    [selectMovements, (_state: RootState, direction: MovementDirection) => direction],
    (items, direction) => items.filter((item) => item.direction === direction),
);

export const selectInboundMovements = createSelector(selectMovements, (items) => items.filter((item) => item.direction === "in"));
export const selectOutboundMovements = createSelector(selectMovements, (items) => items.filter((item) => item.direction === "out"));
export const selectNeutralMovements = createSelector(selectMovements, (items) => items.filter((item) => item.direction === "neutral"));