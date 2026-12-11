// frontend/src/hooks/sales/useOrderApproval.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchPendingApprovals,
    submitOrderForApproval,
    approveOrder,
    rejectOrder,
    escalateOrder,
    withdrawOrderApproval,
    selectPendingApprovals,
    selectPendingApprovalsLoading,
    selectPendingApprovalsError,
} from "@/store/sales";
import type { SalesOrder, SalesOrderApprovalDecisionPayload } from "@/types/sales";

export interface UseOrderApprovalResult {
    pending: SalesOrder[];
    loading: boolean;
    error: string | null;
    loadPending: () => Promise<void>;
    submit: (orderId: string) => Promise<SalesOrder>;
    approve: (orderId: string, payload?: SalesOrderApprovalDecisionPayload) => Promise<SalesOrder>;
    reject: (orderId: string, payload: SalesOrderApprovalDecisionPayload) => Promise<SalesOrder>;
    escalate: (orderId: string, payload: SalesOrderApprovalDecisionPayload) => Promise<SalesOrder>;
    withdraw: (orderId: string, payload: SalesOrderApprovalDecisionPayload) => Promise<SalesOrder>;
}

export const useOrderApproval = (tenantSlug: string): UseOrderApprovalResult => {
    const dispatch = useAppDispatch();
    const pending = useAppSelector(selectPendingApprovals);
    const loading = useAppSelector(selectPendingApprovalsLoading);
    const error = useAppSelector(selectPendingApprovalsError);

    const loadPending = useCallback(async () => { await dispatch(fetchPendingApprovals({ tenantSlug })).unwrap(); }, [dispatch, tenantSlug]);
    const submit = useCallback(async (orderId: string) => dispatch(submitOrderForApproval({ tenantSlug, orderId })).unwrap(), [dispatch, tenantSlug]);
    const approve = useCallback(async (orderId: string, payload?: SalesOrderApprovalDecisionPayload) => dispatch(approveOrder({ tenantSlug, orderId, payload })).unwrap(), [dispatch, tenantSlug]);
    const reject = useCallback(async (orderId: string, payload: SalesOrderApprovalDecisionPayload) => dispatch(rejectOrder({ tenantSlug, orderId, payload })).unwrap(), [dispatch, tenantSlug]);
    const escalate = useCallback(async (orderId: string, payload: SalesOrderApprovalDecisionPayload) => dispatch(escalateOrder({ tenantSlug, orderId, payload })).unwrap(), [dispatch, tenantSlug]);
    const withdraw = useCallback(async (orderId: string, payload: SalesOrderApprovalDecisionPayload) => dispatch(withdrawOrderApproval({ tenantSlug, orderId, payload })).unwrap(), [dispatch, tenantSlug]);

    return useMemo(() => ({ pending, loading, error, loadPending, submit, approve, reject, escalate, withdraw }), [pending, loading, error, loadPending, submit, approve, reject, escalate, withdraw]);
};