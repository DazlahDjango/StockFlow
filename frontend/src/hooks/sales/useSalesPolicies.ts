// frontend/src/hooks/sales/useSalesPolicies.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchPolicies,
    fetchPolicy,
    updatePolicy,
    fetchPolicySnapshot,
    selectPolicies,
    selectPoliciesLoading,
    selectPolicyById,
    selectPolicyDetail,
    selectPolicySnapshot,
} from "@/store/sales";
import type {
    SalesPolicy,
    SalesPolicyFilters,
    SalesPolicyListItem,
    SalesPolicySnapshot,
    SalesPolicyUpdatePayload,
} from "@/types/sales";

export interface UseSalesPoliciesResult {
    items: SalesPolicyListItem[];
    loading: boolean;
    detail: SalesPolicy | null;
    snapshot: SalesPolicySnapshot | null;
    fetchAll: (filters?: SalesPolicyFilters) => Promise<void>;
    fetchOne: (policyId: string) => Promise<SalesPolicy>;
    update: (policyId: string, payload: SalesPolicyUpdatePayload) => Promise<SalesPolicy>;
    loadSnapshot: () => Promise<void>;
    getById: (policyId: string) => SalesPolicyListItem | null;
}

export const useSalesPolicies = (tenantSlug: string): UseSalesPoliciesResult => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectPolicies);
    const loading = useAppSelector(selectPoliciesLoading);
    const detail = useAppSelector(selectPolicyDetail);
    const snapshot = useAppSelector(selectPolicySnapshot);

    const fetchAll = useCallback(async (filters?: SalesPolicyFilters) => { await dispatch(fetchPolicies({ tenantSlug, filters })).unwrap(); }, [dispatch, tenantSlug]);
    const fetchOne = useCallback(async (policyId: string) => dispatch(fetchPolicy({ tenantSlug, policyId })).unwrap(), [dispatch, tenantSlug]);
    const update = useCallback(async (policyId: string, payload: SalesPolicyUpdatePayload) => dispatch(updatePolicy({ tenantSlug, policyId, payload })).unwrap(), [dispatch, tenantSlug]);
    const loadSnapshot = useCallback(async () => { await dispatch(fetchPolicySnapshot({ tenantSlug })).unwrap(); }, [dispatch, tenantSlug]);
    const getById = useCallback((policyId: string) => selectPolicyById({ sales: { policies: { policies: { items, byId: {}, meta: { page: 1, pageSize: 25, totalCount: 0, totalPages: 1 }, filters: {}, loading: false, error: null, lastUpdated: null } } } } as never, policyId), [items]);

    return useMemo(() => ({ items, loading, detail, snapshot, fetchAll, fetchOne, update, loadSnapshot, getById }), [items, loading, detail, snapshot, fetchAll, fetchOne, update, loadSnapshot, getById]);
};