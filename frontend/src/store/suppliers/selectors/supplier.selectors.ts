// frontend/src/store/suppliers/selectors/supplier.selectors.ts

import type { RootState } from "@/store/types";
import { createSelector } from "@reduxjs/toolkit";
import { selectSuppliersState, selectItems, selectDetail, selectLoading, selectError, selectLastUpdated, selectIsEmpty, selectHasError } from "./base.selectors";

const selectSupplierState = (state: RootState) => selectSuppliersState(state).suppliers;

export const selectSupplierItems = (state: RootState) => selectItems(selectSupplierState(state));
export const selectSupplierDetail = (state: RootState) => selectDetail(selectSupplierState(state));
export const selectSupplierSummary = (state: RootState) => selectSupplierState(state).summary;
export const selectSupplierPagination = (state: RootState) => selectSupplierState(state).pagination;
export const selectSupplierFilters = (state: RootState) => selectSupplierState(state).filters;
export const selectSupplierLoading = (state: RootState) => selectLoading(selectSupplierState(state));
export const selectSupplierError = (state: RootState) => selectError(selectSupplierState(state));
export const selectSupplierLastUpdated = (state: RootState) => selectLastUpdated(selectSupplierState(state));
export const selectSupplierIsEmpty = (state: RootState) => selectIsEmpty(selectSupplierState(state));
export const selectSupplierHasError = (state: RootState) => selectHasError(selectSupplierState(state));

export const selectSupplierById = (id: number) => (state: RootState) =>
    selectSupplierItems(state).find((item) => item.id === id) ?? null;

export const selectSupplierPaginationMeta = createSelector(
    [selectSupplierPagination],
    (pagination) => ({
        count: pagination.count,
        page: pagination.page,
        pageSize: pagination.pageSize,
        pages: pagination.pages,
    })
);