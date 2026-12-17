import type { RequestState, PaginatedState, EntityState } from "../types";
import type { SerializableApiError } from "@/services/warehouse";

export const selectLoading = (state: RequestState): boolean => state.loading;
export const selectSubmitting = (state: RequestState): boolean => state.submitting;
export const selectError = (state: RequestState): SerializableApiError | null => state.error;
export const selectLastUpdated = (state: RequestState): number | null => state.lastUpdated;

export const selectItems = <T>(state: PaginatedState<T>): T[] => state.items;
export const selectPagination = <T>(state: PaginatedState<T>) => state.pagination;
export const selectHasNextPage = <T>(state: PaginatedState<T>): boolean => Boolean(state.pagination.next);
export const selectHasPreviousPage = <T>(state: PaginatedState<T>): boolean => Boolean(state.pagination.previous);
export const selectTotalCount = <T>(state: PaginatedState<T>): number => state.pagination.total_count ?? state.pagination.count ?? 0;

export const selectEntity = <T>(state: EntityState<T>): T | null => state.entity;
export const selectEntityId = <T extends { id: number | string }>(state: EntityState<T>): number | string | null => state.entity?.id ?? null;