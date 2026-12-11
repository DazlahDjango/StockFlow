// frontend/src/hooks/sales/useFulfilments.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchFulfilments,
    fetchFulfilment,
    createFulfilment,
    startPicking,
    recordPick,
    completePicking,
    cancelPicking,
    startPacking,
    recordPack,
    completePacking,
    markReadyForDispatch,
    failPacking,
    cancelFulfilment,
    failFulfilment,
    reverseFulfilment,
    reopenFulfilment,
    selectFulfilments,
    selectFulfilmentsLoading,
    selectFulfilmentById,
    selectFulfilmentDetail,
    selectPendingFulfilments,
    selectReadyForDispatchFulfilments,
} from "@/store/sales";
import type {
    Fulfilment,
    FulfilmentCancelPayload,
    FulfilmentCreatePayload,
    FulfilmentFailPayload,
    FulfilmentFilters,
    FulfilmentListItem,
    FulfilmentPackCompletePayload,
    FulfilmentPackRecordPayload,
    FulfilmentPickCancelPayload,
    FulfilmentPickCompletePayload,
    FulfilmentPickRecordPayload,
    FulfilmentPickStartPayload,
    FulfilmentReversePayload,
} from "@/types/sales";

export interface UseFulfilmentsResult {
    items: FulfilmentListItem[];
    loading: boolean;
    pending: FulfilmentListItem[];
    ready: FulfilmentListItem[];
    detail: Fulfilment | null;
    fetchAll: (filters?: FulfilmentFilters) => Promise<void>;
    fetchOne: (fulfilmentId: string) => Promise<Fulfilment>;
    create: (payload: FulfilmentCreatePayload) => Promise<Fulfilment>;
    startPicking: (fulfilmentId: string, payload?: FulfilmentPickStartPayload) => Promise<Fulfilment>;
    recordPick: (fulfilmentId: string, payload: FulfilmentPickRecordPayload) => Promise<Fulfilment>;
    completePicking: (fulfilmentId: string, payload?: FulfilmentPickCompletePayload) => Promise<Fulfilment>;
    cancelPicking: (fulfilmentId: string, payload: FulfilmentPickCancelPayload) => Promise<Fulfilment>;
    startPacking: (fulfilmentId: string) => Promise<Fulfilment>;
    recordPack: (fulfilmentId: string, payload: FulfilmentPackRecordPayload) => Promise<Fulfilment>;
    completePacking: (fulfilmentId: string, payload?: FulfilmentPackCompletePayload) => Promise<Fulfilment>;
    markReadyForDispatch: (fulfilmentId: string) => Promise<Fulfilment>;
    failPacking: (fulfilmentId: string, payload: FulfilmentFailPayload) => Promise<Fulfilment>;
    cancel: (fulfilmentId: string, payload: FulfilmentCancelPayload) => Promise<Fulfilment>;
    fail: (fulfilmentId: string, payload: FulfilmentFailPayload) => Promise<Fulfilment>;
    reverse: (fulfilmentId: string, payload: FulfilmentReversePayload) => Promise<Fulfilment>;
    reopen: (fulfilmentId: string) => Promise<Fulfilment>;
    getById: (fulfilmentId: string) => FulfilmentListItem | null;
}

export const useFulfilments = (tenantSlug: string): UseFulfilmentsResult => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectFulfilments);
    const loading = useAppSelector(selectFulfilmentsLoading);
    const pending = useAppSelector(selectPendingFulfilments);
    const ready = useAppSelector(selectReadyForDispatchFulfilments);
    const detail = useAppSelector(selectFulfilmentDetail);

    const fetchAll = useCallback(async (filters?: FulfilmentFilters) => { await dispatch(fetchFulfilments({ tenantSlug, filters })).unwrap(); }, [dispatch, tenantSlug]);
    const fetchOne = useCallback(async (fulfilmentId: string) => dispatch(fetchFulfilment({ tenantSlug, fulfilmentId })).unwrap(), [dispatch, tenantSlug]);
    const create = useCallback(async (payload: FulfilmentCreatePayload) => dispatch(createFulfilment({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const startPickingHook = useCallback(async (fulfilmentId: string, payload?: FulfilmentPickStartPayload) => dispatch(startPicking({ tenantSlug, fulfilmentId, payload })).unwrap(), [dispatch, tenantSlug]);
    const recordPickHook = useCallback(async (fulfilmentId: string, payload: FulfilmentPickRecordPayload) => dispatch(recordPick({ tenantSlug, fulfilmentId, payload })).unwrap(), [dispatch, tenantSlug]);
    const completePickingHook = useCallback(async (fulfilmentId: string, payload?: FulfilmentPickCompletePayload) => dispatch(completePicking({ tenantSlug, fulfilmentId, payload })).unwrap(), [dispatch, tenantSlug]);
    const cancelPickingHook = useCallback(async (fulfilmentId: string, payload: FulfilmentPickCancelPayload) => dispatch(cancelPicking({ tenantSlug, fulfilmentId, payload })).unwrap(), [dispatch, tenantSlug]);
    const startPackingHook = useCallback(async (fulfilmentId: string) => dispatch(startPacking({ tenantSlug, fulfilmentId })).unwrap(), [dispatch, tenantSlug]);
    const recordPackHook = useCallback(async (fulfilmentId: string, payload: FulfilmentPackRecordPayload) => dispatch(recordPack({ tenantSlug, fulfilmentId, payload })).unwrap(), [dispatch, tenantSlug]);
    const completePackingHook = useCallback(async (fulfilmentId: string, payload?: FulfilmentPackCompletePayload) => dispatch(completePacking({ tenantSlug, fulfilmentId, payload })).unwrap(), [dispatch, tenantSlug]);
    const markReadyHook = useCallback(async (fulfilmentId: string) => dispatch(markReadyForDispatch({ tenantSlug, fulfilmentId })).unwrap(), [dispatch, tenantSlug]);
    const failPackingHook = useCallback(async (fulfilmentId: string, payload: FulfilmentFailPayload) => dispatch(failPacking({ tenantSlug, fulfilmentId, payload })).unwrap(), [dispatch, tenantSlug]);
    const cancelHook = useCallback(async (fulfilmentId: string, payload: FulfilmentCancelPayload) => dispatch(cancelFulfilment({ tenantSlug, fulfilmentId, payload })).unwrap(), [dispatch, tenantSlug]);
    const failHook = useCallback(async (fulfilmentId: string, payload: FulfilmentFailPayload) => dispatch(failFulfilment({ tenantSlug, fulfilmentId, payload })).unwrap(), [dispatch, tenantSlug]);
    const reverseHook = useCallback(async (fulfilmentId: string, payload: FulfilmentReversePayload) => dispatch(reverseFulfilment({ tenantSlug, fulfilmentId, payload })).unwrap(), [dispatch, tenantSlug]);
    const reopenHook = useCallback(async (fulfilmentId: string) => dispatch(reopenFulfilment({ tenantSlug, fulfilmentId })).unwrap(), [dispatch, tenantSlug]);
    const getById = useCallback((fulfilmentId: string) => selectFulfilmentById({ sales: { fulfilments: { fulfilments: { items, byId: {}, meta: { page: 1, pageSize: 25, totalCount: 0, totalPages: 1 }, filters: {}, loading: false, error: null, lastUpdated: null } } } } as never, fulfilmentId), [items]);

    return useMemo(() => ({ items, loading, pending, ready, detail, fetchAll, fetchOne, create, startPicking: startPickingHook, recordPick: recordPickHook, completePicking: completePickingHook, cancelPicking: cancelPickingHook, startPacking: startPackingHook, recordPack: recordPackHook, completePacking: completePackingHook, markReadyForDispatch: markReadyHook, failPacking: failPackingHook, cancel: cancelHook, fail: failHook, reverse: reverseHook, reopen: reopenHook, getById }), [items, loading, pending, ready, detail, fetchAll, fetchOne, create, startPickingHook, recordPickHook, completePickingHook, cancelPickingHook, startPackingHook, recordPackHook, completePackingHook, markReadyHook, failPackingHook, cancelHook, failHook, reverseHook, reopenHook, getById]);
};