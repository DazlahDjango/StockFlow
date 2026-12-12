import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    clearSupplierReferenceError,
    createSupplierReferenceThunk,
    deleteSupplierReferenceThunk,
    fetchSupplierReferenceDetailThunk,
    fetchSupplierReferencesThunk,
    resetSupplierReferenceDetail,
    resetSupplierReferenceState,
    updateSupplierReferenceThunk,
} from "@/store/procurement";
import {
    selectSupplierReferenceDetail,
    selectSupplierReferenceDetailError,
    selectSupplierReferenceDetailLoading,
    selectSupplierReferenceListCount,
    selectSupplierReferenceListError,
    selectSupplierReferenceListHasNext,
    selectSupplierReferenceListHasPrevious,
    selectSupplierReferenceListIsEmpty,
    selectSupplierReferenceListLoading,
    selectSupplierReferenceListMeta,
    selectSupplierReferenceListPage,
    selectSupplierReferenceListPageSize,
    selectSupplierReferenceListTotalPages,
    selectSupplierReferenceMutationError,
    selectSupplierReferenceMutationLastCompletedAt,
    selectSupplierReferenceMutationLoading,
    selectSupplierReferences,
} from "@/store/procurement";
import type { SupplierOrderReferenceFilters, SupplierOrderReferenceInput, SupplierOrderReferenceUpdateInput } from "@/types/procurement";

export const useSupplierOrderReferences = () => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectSupplierReferences);
    const loading = useAppSelector(selectSupplierReferenceListLoading);
    const error = useAppSelector(selectSupplierReferenceListError);
    const count = useAppSelector(selectSupplierReferenceListCount);
    const page = useAppSelector(selectSupplierReferenceListPage);
    const pageSize = useAppSelector(selectSupplierReferenceListPageSize);
    const totalPages = useAppSelector(selectSupplierReferenceListTotalPages);
    const hasNext = useAppSelector(selectSupplierReferenceListHasNext);
    const hasPrevious = useAppSelector(selectSupplierReferenceListHasPrevious);
    const isEmpty = useAppSelector(selectSupplierReferenceListIsEmpty);
    const meta = useAppSelector(selectSupplierReferenceListMeta);
    const mutationLoading = useAppSelector(selectSupplierReferenceMutationLoading);
    const mutationError = useAppSelector(selectSupplierReferenceMutationError);
    const lastCompletedAt = useAppSelector(selectSupplierReferenceMutationLastCompletedAt);

    const fetchList = useCallback((tenantSlug: string, filters?: SupplierOrderReferenceFilters) => dispatch(fetchSupplierReferencesThunk({ tenantSlug, filters })).unwrap(), [dispatch]);
    const fetchDetail = useCallback((tenantSlug: string, referenceId: number | string) => dispatch(fetchSupplierReferenceDetailThunk({ tenantSlug, referenceId })).unwrap(), [dispatch]);
    const create = useCallback((tenantSlug: string, payload: SupplierOrderReferenceInput) => dispatch(createSupplierReferenceThunk({ tenantSlug, payload })).unwrap(), [dispatch]);
    const update = useCallback((tenantSlug: string, referenceId: number | string, payload: SupplierOrderReferenceUpdateInput) => dispatch(updateSupplierReferenceThunk({ tenantSlug, referenceId, payload })).unwrap(), [dispatch]);
    const remove = useCallback((tenantSlug: string, referenceId: number | string) => dispatch(deleteSupplierReferenceThunk({ tenantSlug, referenceId })).unwrap(), [dispatch]);
    const resetList = useCallback(() => dispatch(resetSupplierReferenceState()), [dispatch]);
    const resetDetail = useCallback(() => dispatch(resetSupplierReferenceDetail()), [dispatch]);
    const clearError = useCallback(() => dispatch(clearSupplierReferenceError()), [dispatch]);

    return useMemo(() => ({ items, loading, error, count, page, pageSize, totalPages, hasNext, hasPrevious, isEmpty, meta, mutationLoading, mutationError, lastCompletedAt, fetchList, fetchDetail, create, update, remove, resetList, resetDetail, clearError }), [items, loading, error, count, page, pageSize, totalPages, hasNext, hasPrevious, isEmpty, meta, mutationLoading, mutationError, lastCompletedAt, fetchList, fetchDetail, create, update, remove, resetList, resetDetail, clearError]);
};

export const useSupplierOrderReferenceDetail = () => {
    const dispatch = useAppDispatch();
    const item = useAppSelector(selectSupplierReferenceDetail);
    const loading = useAppSelector(selectSupplierReferenceDetailLoading);
    const error = useAppSelector(selectSupplierReferenceDetailError);
    const mutationLoading = useAppSelector(selectSupplierReferenceMutationLoading);
    const mutationError = useAppSelector(selectSupplierReferenceMutationError);

    const fetchDetail = useCallback((tenantSlug: string, referenceId: number | string) => dispatch(fetchSupplierReferenceDetailThunk({ tenantSlug, referenceId })).unwrap(), [dispatch]);
    const update = useCallback((tenantSlug: string, referenceId: number | string, payload: SupplierOrderReferenceUpdateInput) => dispatch(updateSupplierReferenceThunk({ tenantSlug, referenceId, payload })).unwrap(), [dispatch]);
    const remove = useCallback((tenantSlug: string, referenceId: number | string) => dispatch(deleteSupplierReferenceThunk({ tenantSlug, referenceId })).unwrap(), [dispatch]);
    const reset = useCallback(() => dispatch(resetSupplierReferenceDetail()), [dispatch]);

    return useMemo(() => ({ item, loading, error, mutationLoading, mutationError, fetchDetail, update, remove, reset }), [item, loading, error, mutationLoading, mutationError, fetchDetail, update, remove, reset]);
};