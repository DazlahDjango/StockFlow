import type { RootState } from "@/store/types";
import type { ProcurementDetailState, ProcurementListState, ProcurementMutationState, ProcurementSliceError, ProcurementState } from "../types";

export type ProcurementSliceKey = keyof ProcurementState;

export const selectProcurementState = (state: RootState): ProcurementState => state.procurement;

export const selectProcurementSlice = <K extends ProcurementSliceKey>(key: K) => (state: RootState) => state.procurement[key];

export const selectListItems = <T>(slice: ProcurementListState<T>) => slice.items;

export const selectListCount = <T>(slice: ProcurementListState<T>) => slice.totalCount;

export const selectListPage = <T>(slice: ProcurementListState<T>) => slice.page;

export const selectListPageSize = <T>(slice: ProcurementListState<T>) => slice.pageSize;

export const selectListTotalPages = <T>(slice: ProcurementListState<T>) => slice.totalPages;

export const selectListNext = <T>(slice: ProcurementListState<T>) => slice.next;

export const selectListPrevious = <T>(slice: ProcurementListState<T>) => slice.previous;

export const selectListLoading = <T>(slice: ProcurementListState<T>) => slice.loading;

export const selectListError = <T>(slice: ProcurementListState<T>) => slice.error;

export const selectListHasNext = <T>(slice: ProcurementListState<T>) => slice.next !== null;

export const selectListHasPrevious = <T>(slice: ProcurementListState<T>) => slice.previous !== null;

export const selectListIsEmpty = <T>(slice: ProcurementListState<T>) => slice.items.length === 0 && !slice.loading;

export const selectListHasError = <T>(slice: ProcurementListState<T>) => slice.error !== null;

export const selectDetailItem = <T>(slice: ProcurementDetailState<T>) => slice.item;

export const selectDetailLoading = <T>(slice: ProcurementDetailState<T>) => slice.loading;

export const selectDetailError = <T>(slice: ProcurementDetailState<T>) => slice.error;

export const selectDetailHasError = <T>(slice: ProcurementDetailState<T>) => slice.error !== null;

export const selectMutationLoading = (slice: ProcurementMutationState) => slice.loading;

export const selectMutationError = (slice: ProcurementMutationState) => slice.error;

export const selectMutationLastCompletedAt = (slice: ProcurementMutationState) => slice.lastCompletedAt;

export const selectMutationHasError = (slice: ProcurementMutationState) => slice.error !== null;

export const selectById = <T extends { id: string }>(items: T[], id: string) => items.find((item) => item.id === id) ?? null;

export const selectByIds = <T extends { id: string }>(items: T[], ids: string[]) => {
    const idSet = new Set(ids);
    return items.filter((item) => idSet.has(item.id));
};

export const selectListMeta = <T>(slice: ProcurementListState<T>) => ({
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
    const p = state.procurement;
    return Boolean(
        p.purchaseRequests.list.error || p.purchaseRequests.detail.error ||
        p.purchaseOrders.list.error || p.purchaseOrders.detail.error ||
        p.goodsReceipts.list.error || p.goodsReceipts.detail.error ||
        p.approvals.list.error || p.approvals.detail.error ||
        p.sequences.list.error || p.sequences.detail.error ||
        p.supplierReferences.list.error || p.supplierReferences.detail.error
    );
};

export const selectAnyMutationLoading = (state: RootState): boolean => {
    const p = state.procurement;
    return Boolean(
        p.purchaseRequests.mutation.loading ||
        p.purchaseOrders.mutation.loading ||
        p.goodsReceipts.mutation.loading ||
        p.approvals.mutation.loading ||
        p.sequences.mutation.loading ||
        p.supplierReferences.mutation.loading
    );
};

export type { ProcurementSliceError };