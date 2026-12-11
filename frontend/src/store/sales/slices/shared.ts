// frontend/src/store/sales/shared.ts

import { type PayloadAction } from "@reduxjs/toolkit";
import type { SalesAsyncState, SalesDetailState, SalesEntityState, SalesListMeta } from "../types";

export const emptyListMeta = (): SalesListMeta => ({ page: 1, pageSize: 25, totalCount: 0, totalPages: 0 });

export const emptyAsyncState = (): SalesAsyncState => ({ loading: false, error: null, lastUpdated: null });

export const emptyEntityState = <T, L = T>(): SalesEntityState<T, L> => ({
    ...emptyAsyncState(),
    items: [],
    byId: {},
    meta: emptyListMeta(),
    filters: {},
});

export const emptyDetailState = <T>(): SalesDetailState<T> => ({
    ...emptyAsyncState(),
    data: null,
});

export interface PaginatedPayload<T> {
    items: T[];
    pagination: { page?: number; page_size?: number; total_pages?: number; total_count?: number; count?: number };
}

export const applyPaginated = <T, L>(state: SalesEntityState<T, L>, action: PayloadAction<PaginatedPayload<L>>): void => {
    state.loading = false;
    state.error = null;
    state.lastUpdated = Date.now();
    state.items = action.payload.items;
    state.meta = {
        page: action.payload.pagination.page ?? 1,
        pageSize: action.payload.pagination.page_size ?? 25,
        totalCount: action.payload.pagination.total_count ?? action.payload.pagination.count ?? action.payload.items.length,
        totalPages: action.payload.pagination.total_pages ?? 1,
    };
};

export const applyDetail = <T>(state: SalesDetailState<T>, action: PayloadAction<T>): void => {
    state.loading = false;
    state.error = null;
    state.lastUpdated = Date.now();
    state.data = action.payload;
};

export const applyError = (state: SalesAsyncState, message: string): void => {
    state.loading = false;
    state.error = message;
};

export const applyLoading = (state: SalesAsyncState): void => {
    state.loading = true;
    state.error = null;
};