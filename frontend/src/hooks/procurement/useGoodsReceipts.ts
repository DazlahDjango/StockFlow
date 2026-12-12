import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    cancelGoodsReceiptThunk,
    clearGoodsReceiptError,
    createGoodsReceiptThunk,
    deleteGoodsReceiptThunk,
    fetchGoodsReceiptDetailThunk,
    fetchGoodsReceiptsThunk,
    postGoodsReceiptThunk,
    resetGoodsReceiptDetail,
    resetGoodsReceiptState,
    reverseGoodsReceiptThunk,
    updateGoodsReceiptThunk,
} from "@/store/procurement";
import {
    selectGoodsReceiptDetail,
    selectGoodsReceiptDetailError,
    selectGoodsReceiptDetailLoading,
    selectGoodsReceiptLineCount,
    selectGoodsReceiptListCount,
    selectGoodsReceiptListError,
    selectGoodsReceiptListHasNext,
    selectGoodsReceiptListHasPrevious,
    selectGoodsReceiptListIsEmpty,
    selectGoodsReceiptListLoading,
    selectGoodsReceiptListMeta,
    selectGoodsReceiptListPage,
    selectGoodsReceiptListPageSize,
    selectGoodsReceiptListTotalPages,
    selectGoodsReceiptMutationError,
    selectGoodsReceiptMutationLastCompletedAt,
    selectGoodsReceiptMutationLoading,
    selectGoodsReceiptPostedLineCount,
    selectGoodsReceipts,
    selectGoodsReceiptTotalQuantity,
} from "@/store/procurement";
import type {
    GoodsReceiptCancelInput,
    GoodsReceiptFilters,
    GoodsReceiptInput,
    GoodsReceiptReverseInput,
    GoodsReceiptUpdateInput,
} from "@/types/procurement";

export const useGoodsReceipts = () => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectGoodsReceipts);
    const loading = useAppSelector(selectGoodsReceiptListLoading);
    const error = useAppSelector(selectGoodsReceiptListError);
    const count = useAppSelector(selectGoodsReceiptListCount);
    const page = useAppSelector(selectGoodsReceiptListPage);
    const pageSize = useAppSelector(selectGoodsReceiptListPageSize);
    const totalPages = useAppSelector(selectGoodsReceiptListTotalPages);
    const hasNext = useAppSelector(selectGoodsReceiptListHasNext);
    const hasPrevious = useAppSelector(selectGoodsReceiptListHasPrevious);
    const isEmpty = useAppSelector(selectGoodsReceiptListIsEmpty);
    const meta = useAppSelector(selectGoodsReceiptListMeta);
    const mutationLoading = useAppSelector(selectGoodsReceiptMutationLoading);
    const mutationError = useAppSelector(selectGoodsReceiptMutationError);
    const lastCompletedAt = useAppSelector(selectGoodsReceiptMutationLastCompletedAt);

    const fetchList = useCallback((tenantSlug: string, filters?: GoodsReceiptFilters) => dispatch(fetchGoodsReceiptsThunk({ tenantSlug, filters })).unwrap(), [dispatch]);
    const fetchDetail = useCallback((tenantSlug: string, receiptId: number | string) => dispatch(fetchGoodsReceiptDetailThunk({ tenantSlug, receiptId })).unwrap(), [dispatch]);
    const create = useCallback((tenantSlug: string, payload: GoodsReceiptInput) => dispatch(createGoodsReceiptThunk({ tenantSlug, payload })).unwrap(), [dispatch]);
    const update = useCallback((tenantSlug: string, receiptId: number | string, payload: GoodsReceiptUpdateInput) => dispatch(updateGoodsReceiptThunk({ tenantSlug, receiptId, payload })).unwrap(), [dispatch]);
    const remove = useCallback((tenantSlug: string, receiptId: number | string) => dispatch(deleteGoodsReceiptThunk({ tenantSlug, receiptId })).unwrap(), [dispatch]);
    const post = useCallback((tenantSlug: string, receiptId: number | string) => dispatch(postGoodsReceiptThunk({ tenantSlug, receiptId })).unwrap(), [dispatch]);
    const cancel = useCallback((tenantSlug: string, receiptId: number | string, payload: GoodsReceiptCancelInput) => dispatch(cancelGoodsReceiptThunk({ tenantSlug, receiptId, payload })).unwrap(), [dispatch]);
    const reverse = useCallback((tenantSlug: string, receiptId: number | string, payload: GoodsReceiptReverseInput) => dispatch(reverseGoodsReceiptThunk({ tenantSlug, receiptId, payload })).unwrap(), [dispatch]);
    const resetList = useCallback(() => dispatch(resetGoodsReceiptState()), [dispatch]);
    const resetDetail = useCallback(() => dispatch(resetGoodsReceiptDetail()), [dispatch]);
    const clearError = useCallback(() => dispatch(clearGoodsReceiptError()), [dispatch]);

    return useMemo(() => ({
        items, loading, error, count, page, pageSize, totalPages, hasNext, hasPrevious, isEmpty, meta, mutationLoading, mutationError, lastCompletedAt,
        fetchList, fetchDetail, create, update, remove, post, cancel, reverse, resetList, resetDetail, clearError,
    }), [items, loading, error, count, page, pageSize, totalPages, hasNext, hasPrevious, isEmpty, meta, mutationLoading, mutationError, lastCompletedAt, fetchList, fetchDetail, create, update, remove, post, cancel, reverse, resetList, resetDetail, clearError]);
};

export const useGoodsReceiptDetail = () => {
    const dispatch = useAppDispatch();
    const item = useAppSelector(selectGoodsReceiptDetail);
    const loading = useAppSelector(selectGoodsReceiptDetailLoading);
    const error = useAppSelector(selectGoodsReceiptDetailError);
    const lineCount = useAppSelector(selectGoodsReceiptLineCount);
    const totalQuantity = useAppSelector(selectGoodsReceiptTotalQuantity);
    const postedLineCount = useAppSelector(selectGoodsReceiptPostedLineCount);
    const mutationLoading = useAppSelector(selectGoodsReceiptMutationLoading);
    const mutationError = useAppSelector(selectGoodsReceiptMutationError);

    const fetchDetail = useCallback((tenantSlug: string, receiptId: number | string) => dispatch(fetchGoodsReceiptDetailThunk({ tenantSlug, receiptId })).unwrap(), [dispatch]);
    const post = useCallback((tenantSlug: string, receiptId: number | string) => dispatch(postGoodsReceiptThunk({ tenantSlug, receiptId })).unwrap(), [dispatch]);
    const cancel = useCallback((tenantSlug: string, receiptId: number | string, payload: GoodsReceiptCancelInput) => dispatch(cancelGoodsReceiptThunk({ tenantSlug, receiptId, payload })).unwrap(), [dispatch]);
    const reverse = useCallback((tenantSlug: string, receiptId: number | string, payload: GoodsReceiptReverseInput) => dispatch(reverseGoodsReceiptThunk({ tenantSlug, receiptId, payload })).unwrap(), [dispatch]);
    const reset = useCallback(() => dispatch(resetGoodsReceiptDetail()), [dispatch]);

    return useMemo(() => ({ item, loading, error, lineCount, totalQuantity, postedLineCount, mutationLoading, mutationError, fetchDetail, post, cancel, reverse, reset }), [item, loading, error, lineCount, totalQuantity, postedLineCount, mutationLoading, mutationError, fetchDetail, post, cancel, reverse, reset]);
};