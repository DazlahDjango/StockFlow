// frontend/src/hooks/sales/useOrders.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchOrders,
    fetchOrder,
    createOrder,
    updateOrder,
    deleteOrder,
    confirmOrder,
    holdOrder,
    releaseOrder,
    cancelOrder,
    fetchOrderPendingAvailability,
    fetchOrderAllowedTransitions,
    exportOrders,
    setOrderFilters,
    clearOrderDetail,
    selectOrders,
    selectOrdersLoading,
    selectOrdersError,
    selectOrderMeta,
    selectOrderFilters,
    selectOrderDetail,
    selectOrderDetailLoading,
    selectOrderDetailError,
    selectOrderById,
    selectOrderPendingAvailability,
    selectOrderAllowedTransitions,
    selectOrderExportData,
    selectOpenOrders,
    selectOrdersPendingApproval,
    selectOrdersOnHold,
} from "@/store/sales";
import type {
    SalesOrder,
    SalesOrderAllowedTransitions,
    SalesOrderCancelPayload,
    SalesOrderConfirmPayload,
    SalesOrderCreatePayload,
    SalesOrderExportResponse,
    SalesOrderFilters,
    SalesOrderHoldPayload,
    SalesOrderListItem,
    SalesOrderPendingAvailabilityRow,
    SalesOrderUpdatePayload,
} from "@/types/sales";

export interface UseOrdersResult {
    items: SalesOrderListItem[];
    loading: boolean;
    error: string | null;
    meta: { page: number; pageSize: number; totalCount: number; totalPages: number };
    filters: Record<string, unknown>;
    open: SalesOrderListItem[];
    pendingApproval: SalesOrderListItem[];
    onHold: SalesOrderListItem[];
    detail: SalesOrder | null;
    detailLoading: boolean;
    detailError: string | null;
    pendingAvailability: SalesOrderPendingAvailabilityRow[] | null;
    allowedTransitions: SalesOrderAllowedTransitions | null;
    exportData: SalesOrderExportResponse | null;
    fetchAll: (filters?: SalesOrderFilters) => Promise<void>;
    fetchOne: (orderId: string) => Promise<SalesOrder>;
    create: (payload: SalesOrderCreatePayload) => Promise<SalesOrder>;
    update: (orderId: string, payload: SalesOrderUpdatePayload) => Promise<SalesOrder>;
    remove: (orderId: string, payload: SalesOrderCancelPayload) => Promise<void>;
    confirm: (orderId: string, payload?: SalesOrderConfirmPayload) => Promise<SalesOrder>;
    hold: (orderId: string, payload?: SalesOrderHoldPayload) => Promise<SalesOrder>;
    release: (orderId: string) => Promise<SalesOrder>;
    cancel: (orderId: string, payload: SalesOrderCancelPayload) => Promise<SalesOrder>;
    loadPendingAvailability: (orderId: string) => Promise<SalesOrderPendingAvailabilityRow[]>;
    loadAllowedTransitions: (orderId: string) => Promise<SalesOrderAllowedTransitions>;
    exportDataCsv: (filters?: SalesOrderFilters) => Promise<SalesOrderExportResponse>;
    setFilters: (filters: Record<string, unknown>) => void;
    clear: () => void;
    getById: (orderId: string) => SalesOrder | null;
}

export const useOrders = (tenantSlug: string): UseOrdersResult => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectOrders);
    const loading = useAppSelector(selectOrdersLoading);
    const error = useAppSelector(selectOrdersError);
    const meta = useAppSelector(selectOrderMeta);
    const filters = useAppSelector(selectOrderFilters);
    const detail = useAppSelector(selectOrderDetail);
    const detailLoading = useAppSelector(selectOrderDetailLoading);
    const detailError = useAppSelector(selectOrderDetailError);
    const open = useAppSelector(selectOpenOrders);
    const pendingApproval = useAppSelector(selectOrdersPendingApproval);
    const onHold = useAppSelector(selectOrdersOnHold);
    const pendingAvailability = useAppSelector(selectOrderPendingAvailability);
    const allowedTransitions = useAppSelector(selectOrderAllowedTransitions);
    const exportData = useAppSelector(selectOrderExportData);

    const fetchAll = useCallback(async (next?: SalesOrderFilters) => { await dispatch(fetchOrders({ tenantSlug, filters: next })).unwrap(); }, [dispatch, tenantSlug]);
    const fetchOne = useCallback(async (orderId: string) => dispatch(fetchOrder({ tenantSlug, orderId })).unwrap(), [dispatch, tenantSlug]);
    const create = useCallback(async (payload: SalesOrderCreatePayload) => dispatch(createOrder({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const update = useCallback(async (orderId: string, payload: SalesOrderUpdatePayload) => dispatch(updateOrder({ tenantSlug, orderId, payload })).unwrap(), [dispatch, tenantSlug]);
    const remove = useCallback(async (orderId: string, payload: SalesOrderCancelPayload) => { await dispatch(deleteOrder({ tenantSlug, orderId, payload })).unwrap(); }, [dispatch, tenantSlug]);
    const confirm = useCallback(async (orderId: string, payload?: SalesOrderConfirmPayload) => dispatch(confirmOrder({ tenantSlug, orderId, payload })).unwrap(), [dispatch, tenantSlug]);
    const hold = useCallback(async (orderId: string, payload?: SalesOrderHoldPayload) => dispatch(holdOrder({ tenantSlug, orderId, payload })).unwrap(), [dispatch, tenantSlug]);
    const release = useCallback(async (orderId: string) => dispatch(releaseOrder({ tenantSlug, orderId })).unwrap(), [dispatch, tenantSlug]);
    const cancel = useCallback(async (orderId: string, payload: SalesOrderCancelPayload) => dispatch(cancelOrder({ tenantSlug, orderId, payload })).unwrap(), [dispatch, tenantSlug]);
    const loadPendingAvailability = useCallback(async (orderId: string) => dispatch(fetchOrderPendingAvailability({ tenantSlug, orderId })).unwrap(), [dispatch, tenantSlug]);
    const loadAllowedTransitions = useCallback(async (orderId: string) => dispatch(fetchOrderAllowedTransitions({ tenantSlug, orderId })).unwrap(), [dispatch, tenantSlug]);
    const exportDataCsv = useCallback(async (next?: SalesOrderFilters) => dispatch(exportOrders({ tenantSlug, filters: next })).unwrap(), [dispatch, tenantSlug]);
    const setFilters = useCallback((next: Record<string, unknown>) => dispatch(setOrderFilters(next)), [dispatch]);
    const clear = useCallback(() => dispatch(clearOrderDetail()), [dispatch]);
    const getById = useCallback((orderId: string) => selectOrderById({ sales: { orders: { orders: { items, byId: {}, meta, filters, loading, error, lastUpdated: null } } } } as never, orderId), [items, meta, filters, loading, error]);

    return useMemo(() => ({ items, loading, error, meta, filters, open, pendingApproval, onHold, detail, detailLoading, detailError, pendingAvailability, allowedTransitions, exportData, fetchAll, fetchOne, create, update, remove, confirm, hold, release, cancel, loadPendingAvailability, loadAllowedTransitions, exportDataCsv, setFilters, clear, getById }), [items, loading, error, meta, filters, open, pendingApproval, onHold, detail, detailLoading, detailError, pendingAvailability, allowedTransitions, exportData, fetchAll, fetchOne, create, update, remove, confirm, hold, release, cancel, loadPendingAvailability, loadAllowedTransitions, exportDataCsv, setFilters, clear, getById]);
};