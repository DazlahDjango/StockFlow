import type { PaginationMeta } from "@/services/accounts";
import { ApiError } from "@/services/accounts";

export interface RequestState {
    loading: boolean;
    submitting: boolean;
    error: ApiError | unknown | null;
    lastUpdated?: number | null; // <--- FIXED: Made optional
}

export interface PaginatedState<T> extends RequestState {
    items: T[];
    pagination: PaginationMeta;
}

export interface EntityState<T> extends RequestState {
    entity: T | null;
}

// Generic helpers to extract standard states
export const selectLoading = (state: RequestState): boolean => state.loading;
export const selectSubmitting = (state: RequestState): boolean => state.submitting;
export const selectError = (state: RequestState): ApiError | unknown | null => state.error;
export const selectLastUpdated = (state: RequestState): number | null | undefined => state.lastUpdated;

// Generic helper for paginated lists
export const selectItems = <T>(state: PaginatedState<T>): T[] => state.items;
export const selectPagination = <T>(state: PaginatedState<T>): PaginationMeta => state.pagination;
export const selectHasNextPage = <T>(state: PaginatedState<T>): boolean => Boolean(state.pagination.next);
export const selectHasPreviousPage = <T>(state: PaginatedState<T>): boolean => Boolean(state.pagination.previous);
export const selectTotalCount = <T>(state: PaginatedState<T>): number => state.pagination.total_count ?? state.pagination.count ?? 0;

// Generic helper for single entities
export const selectEntity = <T>(state: EntityState<T>): T | null => state.entity;
export const selectEntityId = <T extends { id: string }>(state: EntityState<T>): string | null => state.entity?.id ?? null;