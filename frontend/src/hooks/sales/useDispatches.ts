// frontend/src/hooks/sales/useDispatches.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchDispatches,
    fetchDispatch,
    createDispatch,
    markDispatchReady,
    markDispatchInTransit,
    markDispatchDelivered,
    markDispatchFailed,
    cancelDispatch,
    selectDispatches,
    selectDispatchesLoading,
    selectDispatchById,
    selectDispatchDetail,
    selectInTransitDispatches,
} from "@/store/sales";
import type {
    Dispatch,
    DispatchCancelPayload,
    DispatchCreatePayload,
    DispatchDeliverPayload,
    DispatchFailPayload,
    DispatchFilters,
    DispatchListItem,
} from "@/types/sales";

export interface UseDispatchesResult {
    items: DispatchListItem[];
    loading: boolean;
    inTransit: DispatchListItem[];
    detail: Dispatch | null;
    fetchAll: (filters?: DispatchFilters) => Promise<void>;
    fetchOne: (dispatchId: string) => Promise<Dispatch>;
    create: (payload: DispatchCreatePayload) => Promise<Dispatch>;
    markReady: (dispatchId: string) => Promise<Dispatch>;
    markInTransit: (dispatchId: string) => Promise<Dispatch>;
    markDelivered: (dispatchId: string, payload?: DispatchDeliverPayload) => Promise<Dispatch>;
    markFailed: (dispatchId: string, payload: DispatchFailPayload) => Promise<Dispatch>;
    cancel: (dispatchId: string, payload: DispatchCancelPayload) => Promise<Dispatch>;
    getById: (dispatchId: string) => DispatchListItem | null;
}

export const useDispatches = (tenantSlug: string): UseDispatchesResult => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectDispatches);
    const loading = useAppSelector(selectDispatchesLoading);
    const inTransit = useAppSelector(selectInTransitDispatches);
    const detail = useAppSelector(selectDispatchDetail);

    const fetchAll = useCallback(async (filters?: DispatchFilters) => { await dispatch(fetchDispatches({ tenantSlug, filters })).unwrap(); }, [dispatch, tenantSlug]);
    const fetchOne = useCallback(async (dispatchId: string) => dispatch(fetchDispatch({ tenantSlug, dispatchId })).unwrap(), [dispatch, tenantSlug]);
    const create = useCallback(async (payload: DispatchCreatePayload) => dispatch(createDispatch({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const markReady = useCallback(async (dispatchId: string) => dispatch(markDispatchReady({ tenantSlug, dispatchId })).unwrap(), [dispatch, tenantSlug]);
    const markInTransit = useCallback(async (dispatchId: string) => dispatch(markDispatchInTransit({ tenantSlug, dispatchId })).unwrap(), [dispatch, tenantSlug]);
    const markDelivered = useCallback(async (dispatchId: string, payload?: DispatchDeliverPayload) => dispatch(markDispatchDelivered({ tenantSlug, dispatchId, payload })).unwrap(), [dispatch, tenantSlug]);
    const markFailed = useCallback(async (dispatchId: string, payload: DispatchFailPayload) => dispatch(markDispatchFailed({ tenantSlug, dispatchId, payload })).unwrap(), [dispatch, tenantSlug]);
    const cancel = useCallback(async (dispatchId: string, payload: DispatchCancelPayload) => dispatch(cancelDispatch({ tenantSlug, dispatchId, payload })).unwrap(), [dispatch, tenantSlug]);
    const getById = useCallback((dispatchId: string) => selectDispatchById({ sales: { dispatches: { dispatches: { items, byId: {}, meta: { page: 1, pageSize: 25, totalCount: 0, totalPages: 1 }, filters: {}, loading: false, error: null, lastUpdated: null } } } } as never, dispatchId), [items]);

    return useMemo(() => ({ items, loading, inTransit, detail, fetchAll, fetchOne, create, markReady, markInTransit, markDelivered, markFailed, cancel, getById }), [items, loading, inTransit, detail, fetchAll, fetchOne, create, markReady, markInTransit, markDelivered, markFailed, cancel, getById]);
};