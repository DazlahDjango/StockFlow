// frontend/src/store/sales/selectors/base.selectors.ts

import type { SalesAsyncState, SalesDetailState, SalesEntityState } from "../types";

export const selectLoading = (state: SalesAsyncState): boolean => state.loading;
export const selectError = (state: SalesAsyncState): string | null => state.error;
export const selectLastUpdated = (state: SalesAsyncState): number | null => state.lastUpdated;

export const selectItems = <T, L>(state: SalesEntityState<T, L>): L[] => state.items;
export const selectById = <T, L>(state: SalesEntityState<T, L>, id: string): T | null => state.byId[id] ?? null;
export const selectMeta = <T, L>(state: SalesEntityState<T, L>) => state.meta;
export const selectTotalCount = <T, L>(state: SalesEntityState<T, L>): number => state.meta.totalCount;
export const selectTotalPages = <T, L>(state: SalesEntityState<T, L>): number => state.meta.totalPages;
export const selectCurrentPage = <T, L>(state: SalesEntityState<T, L>): number => state.meta.page;
export const selectPageSize = <T, L>(state: SalesEntityState<T, L>): number => state.meta.pageSize;
export const selectHasNextPage = <T, L>(state: SalesEntityState<T, L>): boolean => state.meta.page < state.meta.totalPages;
export const selectHasPreviousPage = <T, L>(state: SalesEntityState<T, L>): boolean => state.meta.page > 1;
export const selectFilters = <T, L>(state: SalesEntityState<T, L>): Record<string, unknown> => state.filters;

export const selectEntity = <T>(state: SalesDetailState<T>): T | null => state.data;
export const selectHasEntity = <T>(state: SalesDetailState<T>): boolean => state.data !== null;