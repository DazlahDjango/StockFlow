// frontend/src/hooks/sales/useOrderLines.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchOrderLines,
    fetchOrderLine,
    createOrderLine,
    updateOrderLine,
    deleteOrderLine,
    reorderOrderLines,
    selectOrderLines,
    selectOrderLineById,
} from "@/store/sales";
import type {
    SalesOrderLine,
    SalesOrderLineCreatePayload,
    SalesOrderLineListItem,
    SalesOrderLineReorderPayload,
    SalesOrderLineUpdatePayload,
} from "@/types/sales";

export interface UseOrderLinesResult {
    items: SalesOrderLineListItem[];
    fetchAll: (orderId: string) => Promise<void>;
    fetchOne: (lineId: string) => Promise<SalesOrderLine>;
    create: (orderId: string, payload: SalesOrderLineCreatePayload) => Promise<SalesOrderLine>;
    update: (lineId: string, payload: SalesOrderLineUpdatePayload) => Promise<SalesOrderLine>;
    remove: (lineId: string) => Promise<void>;
    reorder: (payload: SalesOrderLineReorderPayload) => Promise<SalesOrderLineListItem[]>;
    getById: (lineId: string) => SalesOrderLine | null;
}

export const useOrderLines = (tenantSlug: string): UseOrderLinesResult => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectOrderLines);

    const fetchAll = useCallback(async (orderId: string) => { await dispatch(fetchOrderLines({ tenantSlug, orderId })).unwrap(); }, [dispatch, tenantSlug]);
    const fetchOne = useCallback(async (lineId: string) => dispatch(fetchOrderLine({ tenantSlug, lineId })).unwrap(), [dispatch, tenantSlug]);
    const create = useCallback(async (orderId: string, payload: SalesOrderLineCreatePayload) => dispatch(createOrderLine({ tenantSlug, orderId, payload })).unwrap(), [dispatch, tenantSlug]);
    const update = useCallback(async (lineId: string, payload: SalesOrderLineUpdatePayload) => dispatch(updateOrderLine({ tenantSlug, lineId, payload })).unwrap(), [dispatch, tenantSlug]);
    const remove = useCallback(async (lineId: string) => { await dispatch(deleteOrderLine({ tenantSlug, lineId })).unwrap(); }, [dispatch, tenantSlug]);
    const reorder = useCallback(async (payload: SalesOrderLineReorderPayload) => dispatch(reorderOrderLines({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const getById = useCallback((lineId: string) => selectOrderLineById({ sales: { orders: { orderLines: { items, byId: {}, meta: { page: 1, pageSize: 25, totalCount: 0, totalPages: 1 }, filters: {}, loading: false, error: null, lastUpdated: null } } } } as never, lineId), [items]);

    return useMemo(() => ({ items, fetchAll, fetchOne, create, update, remove, reorder, getById }), [items, fetchAll, fetchOne, create, update, remove, reorder, getById]);
};