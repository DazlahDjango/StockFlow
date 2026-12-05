// frontend/src/store/catalog/selectors/base.selectors.ts

import type { RootState } from "@/store/types";
import type { CatalogState, MutationState, PaginatedState } from "../types";

export type CatalogSliceKey = keyof CatalogState;

export const selectCatalogState = (state: RootState): CatalogState => state.catalog;

export const selectCatalogSlice = <K extends CatalogSliceKey>(key: K) => (state: RootState) => state.catalog[key];

export const selectItems = <T>(slice: PaginatedState<T>) => slice.items;

export const selectCount = <T>(slice: PaginatedState<T>) => slice.count;

export const selectPage = <T>(slice: PaginatedState<T>) => slice.page;

export const selectPageSize = <T>(slice: PaginatedState<T>) => slice.pageSize;

export const selectTotalPages = <T>(slice: PaginatedState<T>) => slice.totalPages;

export const selectNext = <T>(slice: PaginatedState<T>) => slice.next;

export const selectPrevious = <T>(slice: PaginatedState<T>) => slice.previous;

export const selectLoading = <T>(slice: PaginatedState<T>) => slice.loading;

export const selectError = <T>(slice: PaginatedState<T>) => slice.error;

export const selectLastFetchedAt = <T>(slice: PaginatedState<T>) => slice.lastFetchedAt;

export const selectHasNext = <T>(slice: PaginatedState<T>) => slice.next !== null;

export const selectHasPrevious = <T>(slice: PaginatedState<T>) => slice.previous !== null;

export const selectIsEmpty = <T>(slice: PaginatedState<T>) => slice.items.length === 0 && !slice.loading;

export const selectHasError = <T>(slice: PaginatedState<T>) => slice.error !== null;

export const selectCreating = (slice: MutationState) => slice.creating;

export const selectUpdating = (slice: MutationState) => slice.updating;

export const selectDeleting = (slice: MutationState) => slice.deleting;

export const selectActioning = (slice: MutationState) => slice.actioning;

export const selectMutationError = (slice: MutationState) => slice.error;

export const selectIsMutating = (slice: MutationState) => slice.creating || slice.updating || slice.deleting || slice.actioning;

export const selectById = <T extends { id: string }>(items: T[], id: string) => items.find((item) => item.id === id) ?? null;

export const selectByIds = <T extends { id: string }>(items: T[], ids: string[]) => {
    const idSet = new Set(ids);
    return items.filter((item) => idSet.has(item.id));
};

export const selectPaginatedMeta = <T>(slice: PaginatedState<T>) => ({
    count: slice.count,
    page: slice.page,
    pageSize: slice.pageSize,
    totalPages: slice.totalPages,
    next: slice.next,
    previous: slice.previous,
    loading: slice.loading,
    error: slice.error,
    lastFetchedAt: slice.lastFetchedAt,
});