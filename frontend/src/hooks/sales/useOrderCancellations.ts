// frontend/src/hooks/sales/useOrderCancellations.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchCancellations,
    fetchCancellation,
    requestCancellation,
    approveCancellation,
    rejectCancellation,
    fetchCancellationOrder,
    selectCancellations,
    selectCancellationById,
    selectCancellationDetail,
    selectCancellationOrder,
    selectPendingCancellations,
} from "@/store/sales";
import type {
    Cancellation,
    CancellationApprovePayload,
    CancellationFilters,
    CancellationListItem,
    CancellationRejectPayload,
    CancellationRequestPayload,
    SalesOrder,
} from "@/types/sales";

export interface UseOrderCancellationsResult {
    items: CancellationListItem[];
    pending: CancellationListItem[];
    detail: Cancellation | null;
    linkedOrder: SalesOrder | null;
    fetchAll: (filters?: CancellationFilters) => Promise<void>;
    fetchOne: (cancellationId: string) => Promise<Cancellation>;
    request: (payload: CancellationRequestPayload) => Promise<Cancellation>;
    approve: (cancellationId: string, payload?: CancellationApprovePayload) => Promise<Cancellation>;
    reject: (cancellationId: string, payload: CancellationRejectPayload) => Promise<Cancellation>;
    loadOrder: (cancellationId: string) => Promise<SalesOrder>;
    getById: (cancellationId: string) => CancellationListItem | null;
}

export const useOrderCancellations = (tenantSlug: string): UseOrderCancellationsResult => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectCancellations);
    const pending = useAppSelector(selectPendingCancellations);
    const detail = useAppSelector(selectCancellationDetail);
    const linkedOrder = useAppSelector(selectCancellationOrder);

    const fetchAll = useCallback(async (filters?: CancellationFilters) => { await dispatch(fetchCancellations({ tenantSlug, filters })).unwrap(); }, [dispatch, tenantSlug]);
    const fetchOne = useCallback(async (cancellationId: string) => dispatch(fetchCancellation({ tenantSlug, cancellationId })).unwrap(), [dispatch, tenantSlug]);
    const request = useCallback(async (payload: CancellationRequestPayload) => dispatch(requestCancellation({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const approve = useCallback(async (cancellationId: string, payload?: CancellationApprovePayload) => dispatch(approveCancellation({ tenantSlug, cancellationId, payload })).unwrap(), [dispatch, tenantSlug]);
    const reject = useCallback(async (cancellationId: string, payload: CancellationRejectPayload) => dispatch(rejectCancellation({ tenantSlug, cancellationId, payload })).unwrap(), [dispatch, tenantSlug]);
    const loadOrder = useCallback(async (cancellationId: string) => dispatch(fetchCancellationOrder({ tenantSlug, cancellationId })).unwrap(), [dispatch, tenantSlug]);
    const getById = useCallback((cancellationId: string) => selectCancellationById({ sales: { cancellations: { cancellations: { items, byId: {}, meta: { page: 1, pageSize: 25, totalCount: 0, totalPages: 1 }, filters: {}, loading: false, error: null, lastUpdated: null } } } } as never, cancellationId), [items]);

    return useMemo(() => ({ items, pending, detail, linkedOrder, fetchAll, fetchOne, request, approve, reject, loadOrder, getById }), [items, pending, detail, linkedOrder, fetchAll, fetchOne, request, approve, reject, loadOrder, getById]);
};