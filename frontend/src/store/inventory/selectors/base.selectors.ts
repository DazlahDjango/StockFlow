import type { RootState } from "@/store/types";
import type { InventoryDetailState, InventoryListState, InventoryMutationState, InventorySliceError, InventoryState } from "../types";

export type InventorySliceKey = keyof InventoryState;

export const selectInventoryState = (state: RootState): InventoryState => state.inventory;

export const selectInventorySlice = <K extends InventorySliceKey>(key: K) => (state: RootState) => state.inventory[key];

export const selectListItems = <T>(slice: InventoryListState<T>) => slice.items;
export const selectListCount = <T>(slice: InventoryListState<T>) => slice.totalCount;
export const selectListPage = <T>(slice: InventoryListState<T>) => slice.page;
export const selectListPageSize = <T>(slice: InventoryListState<T>) => slice.pageSize;
export const selectListTotalPages = <T>(slice: InventoryListState<T>) => slice.totalPages;
export const selectListNext = <T>(slice: InventoryListState<T>) => slice.next;
export const selectListPrevious = <T>(slice: InventoryListState<T>) => slice.previous;
export const selectListLoading = <T>(slice: InventoryListState<T>) => slice.loading;
export const selectListError = <T>(slice: InventoryListState<T>) => slice.error;
export const selectListHasNext = <T>(slice: InventoryListState<T>) => slice.next !== null;
export const selectListHasPrevious = <T>(slice: InventoryListState<T>) => slice.previous !== null;
export const selectListIsEmpty = <T>(slice: InventoryListState<T>) => slice.items.length === 0 && !slice.loading;
export const selectListHasError = <T>(slice: InventoryListState<T>) => slice.error !== null;

export const selectDetailItem = <T>(slice: InventoryDetailState<T>) => slice.item;
export const selectDetailLoading = <T>(slice: InventoryDetailState<T>) => slice.loading;
export const selectDetailError = <T>(slice: InventoryDetailState<T>) => slice.error;
export const selectDetailHasError = <T>(slice: InventoryDetailState<T>) => slice.error !== null;

export const selectMutationLoading = (slice: InventoryMutationState) => slice.loading;
export const selectMutationError = (slice: InventoryMutationState) => slice.error;
export const selectMutationLastCompletedAt = (slice: InventoryMutationState) => slice.lastCompletedAt;
export const selectMutationHasError = (slice: InventoryMutationState) => slice.error !== null;

export const selectById = <T extends { id: string }>(items: T[], id: string) => items.find((item) => item.id === id) ?? null;
export const selectByIds = <T extends { id: string }>(items: T[], ids: string[]) => {
    const idSet = new Set(ids);
    return items.filter((item) => idSet.has(item.id));
};

export const selectListMeta = <T>(slice: InventoryListState<T>) => ({
    totalCount: slice.totalCount,
    page: slice.page,
    pageSize: slice.pageSize,
    totalPages: slice.totalPages,
    next: slice.next,
    previous: slice.previous,
    loading: slice.loading,
    error: slice.error,
});

export const selectHasAnyError = (state: RootState): boolean => {
    const i = state.inventory;
    return Boolean(
        i.reasons.list.error || i.reasons.detail.error ||
        i.movements.list.error || i.movements.detail.error || i.movements.history.error || i.movements.explanation.error ||
        i.balances.list.error || i.balances.detail.error || i.balances.availability.error ||
        i.reservations.list.error || i.reservations.detail.error ||
        i.transfers.list.error || i.transfers.detail.error ||
        i.adjustments.list.error || i.adjustments.detail.error ||
        i.counts.list.error || i.counts.detail.error || i.counts.variance.error ||
        i.reconciliation.report.error
    );
};

export const selectAnyMutationLoading = (state: RootState): boolean => {
    const i = state.inventory;
    return Boolean(
        i.reasons.mutation.loading ||
        i.reservations.mutation.loading ||
        i.transfers.mutation.loading ||
        i.adjustments.mutation.loading ||
        i.counts.mutation.loading
    );
};

export type { InventorySliceError };