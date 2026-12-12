// frontend/src/hooks/suppliers/useSupplierQuotas.ts

import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchQuotas, fetchQuotaSnapshot, fetchQuotaDetail, setQuotaLimit, setQuotaUsage,
    incrementQuota, decrementQuota, resetQuota, ensureDefaultQuotas, resetQuotaState,
    selectQuotaItems, selectQuotaSnapshot, selectQuotaDetail, selectQuotaLoading, selectQuotaError
} from "@/store/suppliers";
import type { SupplierQuotaKey } from "@/types/suppliers";

export const useSupplierQuotas = (tenantSlug: string) => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectQuotaItems);
    const snapshot = useAppSelector(selectQuotaSnapshot);
    const detail = useAppSelector(selectQuotaDetail);
    const loading = useAppSelector(selectQuotaLoading);
    const error = useAppSelector(selectQuotaError);

    useEffect(() => {
        dispatch(fetchQuotas({ tenantSlug }));
        dispatch(fetchQuotaSnapshot({ tenantSlug }));
        return () => { dispatch(resetQuotaState()); };
    }, [dispatch, tenantSlug]);

    const get = useCallback((key: SupplierQuotaKey, signal?: AbortSignal) => dispatch(fetchQuotaDetail({ tenantSlug, key, signal })).unwrap(), [dispatch, tenantSlug]);
    const setLimit = useCallback((key: SupplierQuotaKey, limit: number) => dispatch(setQuotaLimit({ tenantSlug, key, limit })).unwrap(), [dispatch, tenantSlug]);
    const setUsage = useCallback((key: SupplierQuotaKey, used: number) => dispatch(setQuotaUsage({ tenantSlug, key, used })).unwrap(), [dispatch, tenantSlug]);
    const increment = useCallback((key: SupplierQuotaKey, amount = 1) => dispatch(incrementQuota({ tenantSlug, key, amount })).unwrap(), [dispatch, tenantSlug]);
    const decrement = useCallback((key: SupplierQuotaKey, amount = 1) => dispatch(decrementQuota({ tenantSlug, key, amount })).unwrap(), [dispatch, tenantSlug]);
    const reset = useCallback((key: SupplierQuotaKey) => dispatch(resetQuota({ tenantSlug, key })).unwrap(), [dispatch, tenantSlug]);
    const ensureDefaults = useCallback(() => dispatch(ensureDefaultQuotas({ tenantSlug })).unwrap(), [dispatch, tenantSlug]);

    return { items, snapshot, detail, loading, error, get, setLimit, setUsage, increment, decrement, reset, ensureDefaults };
};