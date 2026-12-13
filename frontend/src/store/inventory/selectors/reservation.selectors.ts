import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { ReservationStatus } from "@/types/inventory";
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

const selectReservationListState = (state: RootState) => state.inventory.reservations.list;
const selectReservationDetailState = (state: RootState) => state.inventory.reservations.detail;
const selectReservationMutationState = (state: RootState) => state.inventory.reservations.mutation;

export const selectReservations = (state: RootState) => selectListItems(selectReservationListState(state));
export const selectReservationListLoading = (state: RootState) => selectListLoading(selectReservationListState(state));
export const selectReservationListError = (state: RootState) => selectListError(selectReservationListState(state));
export const selectReservationListCount = (state: RootState) => selectListCount(selectReservationListState(state));
export const selectReservationListPage = (state: RootState) => selectListPage(selectReservationListState(state));
export const selectReservationListPageSize = (state: RootState) => selectListPageSize(selectReservationListState(state));
export const selectReservationListTotalPages = (state: RootState) => selectListTotalPages(selectReservationListState(state));
export const selectReservationListHasNext = (state: RootState) => selectListHasNext(selectReservationListState(state));
export const selectReservationListHasPrevious = (state: RootState) => selectListHasPrevious(selectReservationListState(state));
export const selectReservationListIsEmpty = (state: RootState) => selectListIsEmpty(selectReservationListState(state));
export const selectReservationListMeta = (state: RootState) => selectListMeta(selectReservationListState(state));

export const selectReservationDetail = (state: RootState) => selectDetailItem(selectReservationDetailState(state));
export const selectReservationDetailLoading = (state: RootState) => selectDetailLoading(selectReservationDetailState(state));
export const selectReservationDetailError = (state: RootState) => selectDetailError(selectReservationDetailState(state));

export const selectReservationMutationLoading = (state: RootState) => selectMutationLoading(selectReservationMutationState(state));
export const selectReservationMutationError = (state: RootState) => selectMutationError(selectReservationMutationState(state));
export const selectReservationMutationLastCompletedAt = (state: RootState) => selectMutationLastCompletedAt(selectReservationMutationState(state));

export const selectReservationById = (state: RootState, id: string) => selectById(selectReservations(state), id);

export const selectReservationsByStatus = createSelector(
    [selectReservations, (_state: RootState, status: ReservationStatus) => status],
    (items, status) => items.filter((item) => item.status === status),
);

export const selectActiveReservations = createSelector(selectReservations, (items) => items.filter((item) => item.status === "active"));
export const selectCommittedReservations = createSelector(selectReservations, (items) => items.filter((item) => item.status === "committed"));
export const selectReleasedReservations = createSelector(selectReservations, (items) => items.filter((item) => item.status === "released"));
export const selectExpiredReservations = createSelector(selectReservations, (items) => items.filter((item) => item.status === "expired"));