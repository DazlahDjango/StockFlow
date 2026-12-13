import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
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

const selectBalanceListState = (state: RootState) => state.inventory.balances.list;
const selectBalanceDetailState = (state: RootState) => state.inventory.balances.detail;
const selectAvailabilityState = (state: RootState) => state.inventory.balances.availability;

export const selectBalances = (state: RootState) => selectListItems(selectBalanceListState(state));
export const selectBalanceListLoading = (state: RootState) => selectListLoading(selectBalanceListState(state));
export const selectBalanceListError = (state: RootState) => selectListError(selectBalanceListState(state));
export const selectBalanceListCount = (state: RootState) => selectListCount(selectBalanceListState(state));
export const selectBalanceListPage = (state: RootState) => selectListPage(selectBalanceListState(state));
export const selectBalanceListPageSize = (state: RootState) => selectListPageSize(selectBalanceListState(state));
export const selectBalanceListTotalPages = (state: RootState) => selectListTotalPages(selectBalanceListState(state));
export const selectBalanceListHasNext = (state: RootState) => selectListHasNext(selectBalanceListState(state));
export const selectBalanceListHasPrevious = (state: RootState) => selectListHasPrevious(selectBalanceListState(state));
export const selectBalanceListIsEmpty = (state: RootState) => selectListIsEmpty(selectBalanceListState(state));
export const selectBalanceListMeta = (state: RootState) => selectListMeta(selectBalanceListState(state));

export const selectBalanceDetail = (state: RootState) => selectDetailItem(selectBalanceDetailState(state));
export const selectBalanceDetailLoading = (state: RootState) => selectDetailLoading(selectBalanceDetailState(state));
export const selectBalanceDetailError = (state: RootState) => selectDetailError(selectBalanceDetailState(state));

export const selectAvailability = (state: RootState) => selectDetailItem(selectAvailabilityState(state));
export const selectAvailabilityLoading = (state: RootState) => selectDetailLoading(selectAvailabilityState(state));
export const selectAvailabilityError = (state: RootState) => selectDetailError(selectAvailabilityState(state));

export const selectBalanceById = (state: RootState, id: string) => selectById(selectBalances(state), id);

export const selectBalancesWithStock = createSelector(selectBalances, (items) => items.filter((item) => Number(item.quantity_on_hand) > 0));
export const selectBalancesWithAvailableStock = createSelector(selectBalances, (items) => items.filter((item) => Number(item.quantity_on_hand) - Number(item.quantity_reserved) > 0));
export const selectOutOfStockBalances = createSelector(selectBalances, (items) => items.filter((item) => Number(item.quantity_on_hand) === 0));