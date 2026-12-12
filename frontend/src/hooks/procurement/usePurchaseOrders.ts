import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    approvePurchaseOrderThunk,
    cancelPurchaseOrderThunk,
    clearPurchaseOrderError,
    closePurchaseOrderThunk,
    createPurchaseOrderThunk,
    deletePurchaseOrderThunk,
    fetchPurchaseOrderDetailThunk,
    fetchPurchaseOrdersThunk,
    rejectPurchaseOrderThunk,
    resetPurchaseOrderDetail,
    resetPurchaseOrderState,
    submitPurchaseOrderThunk,
    updatePurchaseOrderThunk,
} from "@/store/procurement";
import {
    selectPurchaseOrderDetail,
    selectPurchaseOrderDetailError,
    selectPurchaseOrderDetailLoading,
    selectPurchaseOrderLineCount,
    selectPurchaseOrderListCount,
    selectPurchaseOrderListError,
    selectPurchaseOrderListHasNext,
    selectPurchaseOrderListHasPrevious,
    selectPurchaseOrderListIsEmpty,
    selectPurchaseOrderListLoading,
    selectPurchaseOrderListMeta,
    selectPurchaseOrderListPage,
    selectPurchaseOrderListPageSize,
    selectPurchaseOrderListTotalPages,
    selectPurchaseOrderMutationError,
    selectPurchaseOrderMutationLastCompletedAt,
    selectPurchaseOrderMutationLoading,
    selectPurchaseOrderOrderTotal,
    selectPurchaseOrderOutstandingTotal,
    selectPurchaseOrderReceivedTotal,
    selectPurchaseOrders,
} from "@/store/procurement";
import type {
    PurchaseOrderApproveInput,
    PurchaseOrderCancelInput,
    PurchaseOrderFilters,
    PurchaseOrderInput,
    PurchaseOrderRejectInput,
    PurchaseOrderUpdateInput,
} from "@/types/procurement";

export const usePurchaseOrders = () => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectPurchaseOrders);
    const loading = useAppSelector(selectPurchaseOrderListLoading);
    const error = useAppSelector(selectPurchaseOrderListError);
    const count = useAppSelector(selectPurchaseOrderListCount);
    const page = useAppSelector(selectPurchaseOrderListPage);
    const pageSize = useAppSelector(selectPurchaseOrderListPageSize);
    const totalPages = useAppSelector(selectPurchaseOrderListTotalPages);
    const hasNext = useAppSelector(selectPurchaseOrderListHasNext);
    const hasPrevious = useAppSelector(selectPurchaseOrderListHasPrevious);
    const isEmpty = useAppSelector(selectPurchaseOrderListIsEmpty);
    const meta = useAppSelector(selectPurchaseOrderListMeta);
    const mutationLoading = useAppSelector(selectPurchaseOrderMutationLoading);
    const mutationError = useAppSelector(selectPurchaseOrderMutationError);
    const lastCompletedAt = useAppSelector(selectPurchaseOrderMutationLastCompletedAt);

    const fetchList = useCallback((tenantSlug: string, filters?: PurchaseOrderFilters) => dispatch(fetchPurchaseOrdersThunk({ tenantSlug, filters })).unwrap(), [dispatch]);
    const fetchDetail = useCallback((tenantSlug: string, orderId: number | string) => dispatch(fetchPurchaseOrderDetailThunk({ tenantSlug, orderId })).unwrap(), [dispatch]);
    const create = useCallback((tenantSlug: string, payload: PurchaseOrderInput) => dispatch(createPurchaseOrderThunk({ tenantSlug, payload })).unwrap(), [dispatch]);
    const update = useCallback((tenantSlug: string, orderId: number | string, payload: PurchaseOrderUpdateInput) => dispatch(updatePurchaseOrderThunk({ tenantSlug, orderId, payload })).unwrap(), [dispatch]);
    const remove = useCallback((tenantSlug: string, orderId: number | string) => dispatch(deletePurchaseOrderThunk({ tenantSlug, orderId })).unwrap(), [dispatch]);
    const submit = useCallback((tenantSlug: string, orderId: number | string) => dispatch(submitPurchaseOrderThunk({ tenantSlug, orderId })).unwrap(), [dispatch]);
    const approve = useCallback((tenantSlug: string, orderId: number | string, payload?: PurchaseOrderApproveInput) => dispatch(approvePurchaseOrderThunk({ tenantSlug, orderId, payload })).unwrap(), [dispatch]);
    const reject = useCallback((tenantSlug: string, orderId: number | string, payload: PurchaseOrderRejectInput) => dispatch(rejectPurchaseOrderThunk({ tenantSlug, orderId, payload })).unwrap(), [dispatch]);
    const cancel = useCallback((tenantSlug: string, orderId: number | string, payload: PurchaseOrderCancelInput) => dispatch(cancelPurchaseOrderThunk({ tenantSlug, orderId, payload })).unwrap(), [dispatch]);
    const close = useCallback((tenantSlug: string, orderId: number | string) => dispatch(closePurchaseOrderThunk({ tenantSlug, orderId })).unwrap(), [dispatch]);
    const resetList = useCallback(() => dispatch(resetPurchaseOrderState()), [dispatch]);
    const resetDetail = useCallback(() => dispatch(resetPurchaseOrderDetail()), [dispatch]);
    const clearError = useCallback(() => dispatch(clearPurchaseOrderError()), [dispatch]);

    return useMemo(() => ({
        items, loading, error, count, page, pageSize, totalPages, hasNext, hasPrevious, isEmpty, meta, mutationLoading, mutationError, lastCompletedAt,
        fetchList, fetchDetail, create, update, remove, submit, approve, reject, cancel, close, resetList, resetDetail, clearError,
    }), [items, loading, error, count, page, pageSize, totalPages, hasNext, hasPrevious, isEmpty, meta, mutationLoading, mutationError, lastCompletedAt, fetchList, fetchDetail, create, update, remove, submit, approve, reject, cancel, close, resetList, resetDetail, clearError]);
};

export const usePurchaseOrderDetail = () => {
    const dispatch = useAppDispatch();
    const item = useAppSelector(selectPurchaseOrderDetail);
    const loading = useAppSelector(selectPurchaseOrderDetailLoading);
    const error = useAppSelector(selectPurchaseOrderDetailError);
    const lineCount = useAppSelector(selectPurchaseOrderLineCount);
    const outstandingTotal = useAppSelector(selectPurchaseOrderOutstandingTotal);
    const receivedTotal = useAppSelector(selectPurchaseOrderReceivedTotal);
    const orderTotal = useAppSelector(selectPurchaseOrderOrderTotal);
    const mutationLoading = useAppSelector(selectPurchaseOrderMutationLoading);
    const mutationError = useAppSelector(selectPurchaseOrderMutationError);

    const fetchDetail = useCallback((tenantSlug: string, orderId: number | string) => dispatch(fetchPurchaseOrderDetailThunk({ tenantSlug, orderId })).unwrap(), [dispatch]);
    const submit = useCallback((tenantSlug: string, orderId: number | string) => dispatch(submitPurchaseOrderThunk({ tenantSlug, orderId })).unwrap(), [dispatch]);
    const approve = useCallback((tenantSlug: string, orderId: number | string, payload?: PurchaseOrderApproveInput) => dispatch(approvePurchaseOrderThunk({ tenantSlug, orderId, payload })).unwrap(), [dispatch]);
    const reject = useCallback((tenantSlug: string, orderId: number | string, payload: PurchaseOrderRejectInput) => dispatch(rejectPurchaseOrderThunk({ tenantSlug, orderId, payload })).unwrap(), [dispatch]);
    const cancel = useCallback((tenantSlug: string, orderId: number | string, payload: PurchaseOrderCancelInput) => dispatch(cancelPurchaseOrderThunk({ tenantSlug, orderId, payload })).unwrap(), [dispatch]);
    const close = useCallback((tenantSlug: string, orderId: number | string) => dispatch(closePurchaseOrderThunk({ tenantSlug, orderId })).unwrap(), [dispatch]);
    const reset = useCallback(() => dispatch(resetPurchaseOrderDetail()), [dispatch]);

    return useMemo(() => ({ item, loading, error, lineCount, outstandingTotal, receivedTotal, orderTotal, mutationLoading, mutationError, fetchDetail, submit, approve, reject, cancel, close, reset }), [item, loading, error, lineCount, outstandingTotal, receivedTotal, orderTotal, mutationLoading, mutationError, fetchDetail, submit, approve, reject, cancel, close, reset]);
};