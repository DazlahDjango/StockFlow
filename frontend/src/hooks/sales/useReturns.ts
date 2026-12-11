// frontend/src/hooks/sales/useReturns.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchReturns,
    fetchReturn,
    createReturn,
    updateReturnLines,
    submitReturn,
    approveReturn,
    rejectReturn,
    receiveReturn,
    recordReturnLineReceived,
    completeReturnInspection,
    setReturnLineDisposition,
    setReturnBulkDisposition,
    restockReturn,
    writeOffReturn,
    cancelReturn,
    reverseReturn,
    fetchReturnReasons,
    selectReturns,
    selectReturnsLoading,
    selectReturnById,
    selectReturnDetail,
    selectReturnReasons,
    selectPendingReturns,
    selectReturnsRequiringReceipt,
} from "@/store/sales";
import type {
    ReturnOrder,
    ReturnOrderBulkDispositionPayload,
    ReturnOrderCancelPayload,
    ReturnOrderCompleteInspectionPayload,
    ReturnOrderCreatePayload,
    ReturnOrderDecisionPayload,
    ReturnOrderFilters,
    ReturnOrderLineDispositionPayload,
    ReturnOrderLineReceivedPayload,
    ReturnOrderListItem,
    ReturnOrderReceivePayload,
    ReturnOrderReversePayload,
    ReturnOrderUpdateLinesPayload,
    ReturnOrderWriteOffPayload,
    ReturnReasonListResponse,
} from "@/types/sales";

export interface UseReturnsResult {
    items: ReturnOrderListItem[];
    loading: boolean;
    pending: ReturnOrderListItem[];
    requiringReceipt: ReturnOrderListItem[];
    detail: ReturnOrder | null;
    reasons: ReturnReasonListResponse | null;
    fetchAll: (filters?: ReturnOrderFilters) => Promise<void>;
    fetchOne: (returnId: string) => Promise<ReturnOrder>;
    create: (payload: ReturnOrderCreatePayload) => Promise<ReturnOrder>;
    updateLines: (returnId: string, payload: ReturnOrderUpdateLinesPayload) => Promise<ReturnOrder>;
    submit: (returnId: string) => Promise<ReturnOrder>;
    approve: (returnId: string, payload?: ReturnOrderDecisionPayload) => Promise<ReturnOrder>;
    reject: (returnId: string, payload: ReturnOrderDecisionPayload) => Promise<ReturnOrder>;
    receive: (returnId: string, payload?: ReturnOrderReceivePayload) => Promise<ReturnOrder>;
    recordLineReceived: (returnId: string, payload: ReturnOrderLineReceivedPayload) => Promise<ReturnOrder>;
    completeInspection: (returnId: string, payload?: ReturnOrderCompleteInspectionPayload) => Promise<ReturnOrder>;
    setLineDisposition: (returnId: string, payload: ReturnOrderLineDispositionPayload) => Promise<ReturnOrder>;
    setBulkDisposition: (returnId: string, payload: ReturnOrderBulkDispositionPayload) => Promise<ReturnOrder>;
    restock: (returnId: string) => Promise<ReturnOrder>;
    writeOff: (returnId: string, payload?: ReturnOrderWriteOffPayload) => Promise<ReturnOrder>;
    cancel: (returnId: string, payload: ReturnOrderCancelPayload) => Promise<ReturnOrder>;
    reverse: (returnId: string, payload: ReturnOrderReversePayload) => Promise<ReturnOrder>;
    loadReasons: () => Promise<void>;
    getById: (returnId: string) => ReturnOrderListItem | null;
}

export const useReturns = (tenantSlug: string): UseReturnsResult => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectReturns);
    const loading = useAppSelector(selectReturnsLoading);
    const pending = useAppSelector(selectPendingReturns);
    const requiringReceipt = useAppSelector(selectReturnsRequiringReceipt);
    const detail = useAppSelector(selectReturnDetail);
    const reasons = useAppSelector(selectReturnReasons);

    const fetchAll = useCallback(async (filters?: ReturnOrderFilters) => { await dispatch(fetchReturns({ tenantSlug, filters })).unwrap(); }, [dispatch, tenantSlug]);
    const fetchOne = useCallback(async (returnId: string) => dispatch(fetchReturn({ tenantSlug, returnId })).unwrap(), [dispatch, tenantSlug]);
    const create = useCallback(async (payload: ReturnOrderCreatePayload) => dispatch(createReturn({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const updateLines = useCallback(async (returnId: string, payload: ReturnOrderUpdateLinesPayload) => dispatch(updateReturnLines({ tenantSlug, returnId, payload })).unwrap(), [dispatch, tenantSlug]);
    const submit = useCallback(async (returnId: string) => dispatch(submitReturn({ tenantSlug, returnId })).unwrap(), [dispatch, tenantSlug]);
    const approve = useCallback(async (returnId: string, payload?: ReturnOrderDecisionPayload) => dispatch(approveReturn({ tenantSlug, returnId, payload })).unwrap(), [dispatch, tenantSlug]);
    const reject = useCallback(async (returnId: string, payload: ReturnOrderDecisionPayload) => dispatch(rejectReturn({ tenantSlug, returnId, payload })).unwrap(), [dispatch, tenantSlug]);
    const receive = useCallback(async (returnId: string, payload?: ReturnOrderReceivePayload) => dispatch(receiveReturn({ tenantSlug, returnId, payload })).unwrap(), [dispatch, tenantSlug]);
    const recordLineReceived = useCallback(async (returnId: string, payload: ReturnOrderLineReceivedPayload) => dispatch(recordReturnLineReceived({ tenantSlug, returnId, payload })).unwrap(), [dispatch, tenantSlug]);
    const completeInspection = useCallback(async (returnId: string, payload?: ReturnOrderCompleteInspectionPayload) => dispatch(completeReturnInspection({ tenantSlug, returnId, payload })).unwrap(), [dispatch, tenantSlug]);
    const setLineDisposition = useCallback(async (returnId: string, payload: ReturnOrderLineDispositionPayload) => dispatch(setReturnLineDisposition({ tenantSlug, returnId, payload })).unwrap(), [dispatch, tenantSlug]);
    const setBulkDisposition = useCallback(async (returnId: string, payload: ReturnOrderBulkDispositionPayload) => dispatch(setReturnBulkDisposition({ tenantSlug, returnId, payload })).unwrap(), [dispatch, tenantSlug]);
    const restock = useCallback(async (returnId: string) => dispatch(restockReturn({ tenantSlug, returnId })).unwrap(), [dispatch, tenantSlug]);
    const writeOff = useCallback(async (returnId: string, payload?: ReturnOrderWriteOffPayload) => dispatch(writeOffReturn({ tenantSlug, returnId, payload })).unwrap(), [dispatch, tenantSlug]);
    const cancel = useCallback(async (returnId: string, payload: ReturnOrderCancelPayload) => dispatch(cancelReturn({ tenantSlug, returnId, payload })).unwrap(), [dispatch, tenantSlug]);
    const reverse = useCallback(async (returnId: string, payload: ReturnOrderReversePayload) => dispatch(reverseReturn({ tenantSlug, returnId, payload })).unwrap(), [dispatch, tenantSlug]);
    const loadReasons = useCallback(async () => { await dispatch(fetchReturnReasons({ tenantSlug })).unwrap(); }, [dispatch, tenantSlug]);
    const getById = useCallback((returnId: string) => selectReturnById({ sales: { returns: { returns: { items, byId: {}, meta: { page: 1, pageSize: 25, totalCount: 0, totalPages: 1 }, filters: {}, loading: false, error: null, lastUpdated: null } } } } as never, returnId), [items]);

    return useMemo(() => ({ items, loading, pending, requiringReceipt, detail, reasons, fetchAll, fetchOne, create, updateLines, submit, approve, reject, receive, recordLineReceived, completeInspection, setLineDisposition, setBulkDisposition, restock, writeOff, cancel, reverse, loadReasons, getById }), [items, loading, pending, requiringReceipt, detail, reasons, fetchAll, fetchOne, create, updateLines, submit, approve, reject, receive, recordLineReceived, completeInspection, setLineDisposition, setBulkDisposition, restock, writeOff, cancel, reverse, loadReasons, getById]);
};