import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { SupplierOrderReferenceStatus } from "@/types/procurement";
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

const selectSupplierReferenceListState = (state: RootState) => state.procurement.supplierReferences.list;
const selectSupplierReferenceDetailState = (state: RootState) => state.procurement.supplierReferences.detail;
const selectSupplierReferenceMutationState = (state: RootState) => state.procurement.supplierReferences.mutation;

export const selectSupplierReferences = (state: RootState) => selectListItems(selectSupplierReferenceListState(state));
export const selectSupplierReferenceListLoading = (state: RootState) => selectListLoading(selectSupplierReferenceListState(state));
export const selectSupplierReferenceListError = (state: RootState) => selectListError(selectSupplierReferenceListState(state));
export const selectSupplierReferenceListCount = (state: RootState) => selectListCount(selectSupplierReferenceListState(state));
export const selectSupplierReferenceListPage = (state: RootState) => selectListPage(selectSupplierReferenceListState(state));
export const selectSupplierReferenceListPageSize = (state: RootState) => selectListPageSize(selectSupplierReferenceListState(state));
export const selectSupplierReferenceListTotalPages = (state: RootState) => selectListTotalPages(selectSupplierReferenceListState(state));
export const selectSupplierReferenceListHasNext = (state: RootState) => selectListHasNext(selectSupplierReferenceListState(state));
export const selectSupplierReferenceListHasPrevious = (state: RootState) => selectListHasPrevious(selectSupplierReferenceListState(state));
export const selectSupplierReferenceListIsEmpty = (state: RootState) => selectListIsEmpty(selectSupplierReferenceListState(state));
export const selectSupplierReferenceListMeta = (state: RootState) => selectListMeta(selectSupplierReferenceListState(state));

export const selectSupplierReferenceDetail = (state: RootState) => selectDetailItem(selectSupplierReferenceDetailState(state));
export const selectSupplierReferenceDetailLoading = (state: RootState) => selectDetailLoading(selectSupplierReferenceDetailState(state));
export const selectSupplierReferenceDetailError = (state: RootState) => selectDetailError(selectSupplierReferenceDetailState(state));

export const selectSupplierReferenceMutationLoading = (state: RootState) => selectMutationLoading(selectSupplierReferenceMutationState(state));
export const selectSupplierReferenceMutationError = (state: RootState) => selectMutationError(selectSupplierReferenceMutationState(state));
export const selectSupplierReferenceMutationLastCompletedAt = (state: RootState) => selectMutationLastCompletedAt(selectSupplierReferenceMutationState(state));

export const selectSupplierReferenceById = (state: RootState, id: string) => selectById(selectSupplierReferences(state), id);

export const selectSupplierReferencesByStatus = createSelector(
    [selectSupplierReferences, (_state: RootState, status: SupplierOrderReferenceStatus) => status],
    (items, status) => items.filter((item) => item.status === status),
);

export const selectActiveSupplierReferences = createSelector(selectSupplierReferences, (items) => items.filter((item) => item.status === "active"));

export const selectSupplierReferencesForOrder = createSelector(
    [selectSupplierReferences, (_state: RootState, orderId: string) => orderId],
    (items, orderId) => items.filter((item) => item.purchase_order === orderId),
);