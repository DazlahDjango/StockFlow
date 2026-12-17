import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchBalances, fetchBalanceDetail, fetchAvailability, clearBalanceError } from "@/store/inventory";
import { selectBalances, selectBalanceListLoading, selectBalanceListError, selectBalanceListMeta, selectBalanceDetail, selectBalanceDetailLoading, selectBalanceDetailError, selectAvailability, selectAvailabilityLoading, selectAvailabilityError, selectBalancesWithStock, selectBalancesWithAvailableStock, selectOutOfStockBalances } from "@/store/inventory";

interface ListHookOptions {
    autoLoad?: boolean;
}

export const useBalances = (tenantSlug: string, filters?: Record<string, unknown>, options: ListHookOptions = {}) => {
    const dispatch = useAppDispatch();
    const autoLoad = options.autoLoad ?? true;
    const balances = useAppSelector(selectBalances);
    const loading = useAppSelector(selectBalanceListLoading);
    const error = useAppSelector(selectBalanceListError);
    const meta = useAppSelector(selectBalanceListMeta);
    const withStock = useAppSelector(selectBalancesWithStock);
    const withAvailable = useAppSelector(selectBalancesWithAvailableStock);
    const outOfStock = useAppSelector(selectOutOfStockBalances);

    const load = useCallback(() => {
        if (!tenantSlug) return undefined;
        return dispatch(fetchBalances({ tenantSlug, filters }));
    }, [dispatch, tenantSlug, filters]);

    useEffect(() => {
        if (autoLoad) load();
    }, [autoLoad, load]);

    const clearError = useCallback(() => {
        dispatch(clearBalanceError());
    }, [dispatch]);

    return { balances, withStock, withAvailable, outOfStock, loading, error, meta, load, clearError };
};

export const useBalanceDetail = (tenantSlug: string, id?: string) => {
    const dispatch = useAppDispatch();
    const balance = useAppSelector(selectBalanceDetail);
    const loading = useAppSelector(selectBalanceDetailLoading);
    const error = useAppSelector(selectBalanceDetailError);

    useEffect(() => {
        if (tenantSlug && id) {
            dispatch(fetchBalanceDetail({ tenantSlug, id }));
        }
    }, [dispatch, tenantSlug, id]);

    return { balance, loading, error };
};

export const useAvailability = (tenantSlug: string, filters: { product: string, warehouse?: string }) => {
    const dispatch = useAppDispatch();
    const availability = useAppSelector(selectAvailability);
    const loading = useAppSelector(selectAvailabilityLoading);
    const error = useAppSelector(selectAvailabilityError);

    useEffect(() => {
        if (tenantSlug && filters.product) {
            dispatch(fetchAvailability({ tenantSlug, filters }));
        }
    }, [dispatch, tenantSlug, filters]);

    return { availability, loading, error };
};