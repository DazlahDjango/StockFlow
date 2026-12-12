import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    cancelPurchaseRequestThunk,
    clearPurchaseRequestError,
    convertPurchaseRequestThunk,
    createPurchaseRequestThunk,
    deletePurchaseRequestThunk,
    fetchPurchaseRequestDetailThunk,
    fetchPurchaseRequestsThunk,
    resetPurchaseRequestDetail,
    resetPurchaseRequestState,
    submitPurchaseRequestThunk,
    updatePurchaseRequestThunk,
} from "@/store/procurement";
import {
    selectPurchaseRequestCount,
    selectPurchaseRequestDetail,
    selectPurchaseRequestDetailError,
    selectPurchaseRequestDetailLoading,
    selectPurchaseRequestError,
    selectPurchaseRequestEstimatedTotal,
    selectPurchaseRequestHasNext,
    selectPurchaseRequestHasPrevious,
    selectPurchaseRequestIsEmpty,
    selectPurchaseRequestLineCount,
    selectPurchaseRequestListMeta,
    selectPurchaseRequestLoading,
    selectPurchaseRequestMutationError,
    selectPurchaseRequestMutationLastCompletedAt,
    selectPurchaseRequestMutationLoading,
    selectPurchaseRequestPage,
    selectPurchaseRequestPageSize,
    selectPurchaseRequests,
    selectPurchaseRequestTotalPages,
    selectPurchaseRequestTotalQuantity,
} from "@/store/procurement";
import type {
    PurchaseRequestCancelInput,
    PurchaseRequestConvertInput,
    PurchaseRequestFilters,
    PurchaseRequestInput,
    PurchaseRequestUpdateInput,
} from "@/types/procurement";

export const usePurchaseRequests = () => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectPurchaseRequests);
    const loading = useAppSelector(selectPurchaseRequestLoading);
    const error = useAppSelector(selectPurchaseRequestError);
    const count = useAppSelector(selectPurchaseRequestCount);
    const page = useAppSelector(selectPurchaseRequestPage);
    const pageSize = useAppSelector(selectPurchaseRequestPageSize);
    const totalPages = useAppSelector(selectPurchaseRequestTotalPages);
    const hasNext = useAppSelector(selectPurchaseRequestHasNext);
    const hasPrevious = useAppSelector(selectPurchaseRequestHasPrevious);
    const isEmpty = useAppSelector(selectPurchaseRequestIsEmpty);
    const meta = useAppSelector(selectPurchaseRequestListMeta);
    const mutationLoading = useAppSelector(selectPurchaseRequestMutationLoading);
    const mutationError = useAppSelector(selectPurchaseRequestMutationError);
    const lastCompletedAt = useAppSelector(selectPurchaseRequestMutationLastCompletedAt);

    const fetchList = useCallback((tenantSlug: string, filters?: PurchaseRequestFilters) => dispatch(fetchPurchaseRequestsThunk({ tenantSlug, filters })).unwrap(), [dispatch]);
    const fetchDetail = useCallback((tenantSlug: string, requestId: number | string) => dispatch(fetchPurchaseRequestDetailThunk({ tenantSlug, requestId })).unwrap(), [dispatch]);
    const create = useCallback((tenantSlug: string, payload: PurchaseRequestInput) => dispatch(createPurchaseRequestThunk({ tenantSlug, payload })).unwrap(), [dispatch]);
    const update = useCallback((tenantSlug: string, requestId: number | string, payload: PurchaseRequestUpdateInput) => dispatch(updatePurchaseRequestThunk({ tenantSlug, requestId, payload })).unwrap(), [dispatch]);
    const remove = useCallback((tenantSlug: string, requestId: number | string) => dispatch(deletePurchaseRequestThunk({ tenantSlug, requestId })).unwrap(), [dispatch]);
    const submit = useCallback((tenantSlug: string, requestId: number | string) => dispatch(submitPurchaseRequestThunk({ tenantSlug, requestId })).unwrap(), [dispatch]);
    const cancel = useCallback((tenantSlug: string, requestId: number | string, payload: PurchaseRequestCancelInput) => dispatch(cancelPurchaseRequestThunk({ tenantSlug, requestId, payload })).unwrap(), [dispatch]);
    const convert = useCallback((tenantSlug: string, requestId: number | string, payload: PurchaseRequestConvertInput) => dispatch(convertPurchaseRequestThunk({ tenantSlug, requestId, payload })).unwrap(), [dispatch]);
    const resetList = useCallback(() => dispatch(resetPurchaseRequestState()), [dispatch]);
    const resetDetail = useCallback(() => dispatch(resetPurchaseRequestDetail()), [dispatch]);
    const clearError = useCallback(() => dispatch(clearPurchaseRequestError()), [dispatch]);

    return useMemo(() => ({
        items,
        loading,
        error,
        count,
        page,
        pageSize,
        totalPages,
        hasNext,
        hasPrevious,
        isEmpty,
        meta,
        mutationLoading,
        mutationError,
        lastCompletedAt,
        fetchList,
        fetchDetail,
        create,
        update,
        remove,
        submit,
        cancel,
        convert,
        resetList,
        resetDetail,
        clearError,
    }), [items, loading, error, count, page, pageSize, totalPages, hasNext, hasPrevious, isEmpty, meta, mutationLoading, mutationError, lastCompletedAt, fetchList, fetchDetail, create, update, remove, submit, cancel, convert, resetList, resetDetail, clearError]);
};

export const usePurchaseRequestDetail = () => {
    const dispatch = useAppDispatch();
    const item = useAppSelector(selectPurchaseRequestDetail);
    const loading = useAppSelector(selectPurchaseRequestDetailLoading);
    const error = useAppSelector(selectPurchaseRequestDetailError);
    const lineCount = useAppSelector(selectPurchaseRequestLineCount);
    const totalQuantity = useAppSelector(selectPurchaseRequestTotalQuantity);
    const estimatedTotal = useAppSelector(selectPurchaseRequestEstimatedTotal);
    const mutationLoading = useAppSelector(selectPurchaseRequestMutationLoading);
    const mutationError = useAppSelector(selectPurchaseRequestMutationError);

    const fetchDetail = useCallback((tenantSlug: string, requestId: number | string) => dispatch(fetchPurchaseRequestDetailThunk({ tenantSlug, requestId })).unwrap(), [dispatch]);
    const submit = useCallback((tenantSlug: string, requestId: number | string) => dispatch(submitPurchaseRequestThunk({ tenantSlug, requestId })).unwrap(), [dispatch]);
    const cancel = useCallback((tenantSlug: string, requestId: number | string, payload: PurchaseRequestCancelInput) => dispatch(cancelPurchaseRequestThunk({ tenantSlug, requestId, payload })).unwrap(), [dispatch]);
    const convert = useCallback((tenantSlug: string, requestId: number | string, payload: PurchaseRequestConvertInput) => dispatch(convertPurchaseRequestThunk({ tenantSlug, requestId, payload })).unwrap(), [dispatch]);
    const reset = useCallback(() => dispatch(resetPurchaseRequestDetail()), [dispatch]);

    return useMemo(() => ({ item, loading, error, lineCount, totalQuantity, estimatedTotal, mutationLoading, mutationError, fetchDetail, submit, cancel, convert, reset }), [item, loading, error, lineCount, totalQuantity, estimatedTotal, mutationLoading, mutationError, fetchDetail, submit, cancel, convert, reset]);
};