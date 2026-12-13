import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchTransfers, fetchTransferDetail, createTransfer, approveTransfer, completeTransfer, cancelTransfer, clearTransferError } from "@/store/inventory";
import { selectTransfers, selectTransferListLoading, selectTransferListError, selectTransferListMeta, selectTransferDetail, selectTransferDetailLoading, selectTransferDetailError, selectTransferMutationLoading, selectTransferMutationError, selectDraftTransfers, selectPendingTransfers, selectApprovedTransfers, selectInTransitTransfers, selectCompletedTransfers, selectCancelledTransfers, selectTransferLineCount, selectTransferTotalQuantity } from "@/store/inventory";
import type { CreateTransferPayload } from "@/types/inventory";

export const useTransfers = (tenantSlug: string, filters?: Record<string, unknown>) => {
    const dispatch = useAppDispatch();
    const transfers = useAppSelector(selectTransfers);
    const loading = useAppSelector(selectTransferListLoading);
    const error = useAppSelector(selectTransferListError);
    const meta = useAppSelector(selectTransferListMeta);
    const draft = useAppSelector(selectDraftTransfers);
    const pending = useAppSelector(selectPendingTransfers);
    const approved = useAppSelector(selectApprovedTransfers);
    const inTransit = useAppSelector(selectInTransitTransfers);
    const completed = useAppSelector(selectCompletedTransfers);
    const cancelled = useAppSelector(selectCancelledTransfers);
    const mutationLoading = useAppSelector(selectTransferMutationLoading);
    const mutationError = useAppSelector(selectTransferMutationError);

    const load = useCallback(() => {
        if (tenantSlug) {
            dispatch(fetchTransfers({ tenantSlug, filters }));
        }
    }, [dispatch, tenantSlug, filters]);

    useEffect(() => {
        load();
    }, [load]);

    const create = useCallback(async (payload: CreateTransferPayload, idempotencyKey: string) => {
        return await dispatch(createTransfer({ tenantSlug, payload, idempotencyKey })).unwrap();
    }, [dispatch, tenantSlug]);

    const approve = useCallback(async (id: string) => {
        return await dispatch(approveTransfer({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const complete = useCallback(async (id: string, idempotencyKey: string) => {
        return await dispatch(completeTransfer({ tenantSlug, id, idempotencyKey })).unwrap();
    }, [dispatch, tenantSlug]);

    const cancel = useCallback(async (id: string) => {
        return await dispatch(cancelTransfer({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const clearError = useCallback(() => {
        dispatch(clearTransferError());
    }, [dispatch]);

    return { transfers, draft, pending, approved, inTransit, completed, cancelled, loading, error, meta, mutationLoading, mutationError, load, create, approve, complete, cancel, clearError };
};

export const useTransferDetail = (tenantSlug: string, id?: string) => {
    const dispatch = useAppDispatch();
    const transfer = useAppSelector(selectTransferDetail);
    const loading = useAppSelector(selectTransferDetailLoading);
    const error = useAppSelector(selectTransferDetailError);
    const lineCount = useAppSelector(selectTransferLineCount);
    const totalQuantity = useAppSelector(selectTransferTotalQuantity);

    useEffect(() => {
        if (tenantSlug && id) {
            dispatch(fetchTransferDetail({ tenantSlug, id }));
        }
    }, [dispatch, tenantSlug, id]);

    return { transfer, loading, error, lineCount, totalQuantity };
};