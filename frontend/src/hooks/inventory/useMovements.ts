import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchMovements, fetchMovementDetail, fetchMovementHistory, fetchBalanceExplanation, createMovement, clearMovementError, resetMovementDetail } from "@/store/inventory";
import { selectMovements, selectMovementListLoading, selectMovementListError, selectMovementListMeta, selectMovementDetail, selectMovementDetailLoading, selectMovementDetailError, selectMovementHistory, selectMovementHistoryLoading, selectMovementHistoryError, selectMovementHistoryEmpty, selectBalanceExplanation, selectBalanceExplanationLoading, selectBalanceExplanationError, selectInboundMovements, selectOutboundMovements, selectNeutralMovements, selectMovementMutationLoading, selectMovementMutationError } from "@/store/inventory";
import type { StockMovementPayload } from "@/types/inventory";

export const useMovements = (tenantSlug: string, filters?: Record<string, unknown>) => {
    const dispatch = useAppDispatch();
    const movements = useAppSelector(selectMovements);
    const loading = useAppSelector(selectMovementListLoading);
    const error = useAppSelector(selectMovementListError);
    const meta = useAppSelector(selectMovementListMeta);
    const inbound = useAppSelector(selectInboundMovements);
    const outbound = useAppSelector(selectOutboundMovements);
    const neutral = useAppSelector(selectNeutralMovements);
    const mutationLoading = useAppSelector(selectMovementMutationLoading);
    const mutationError = useAppSelector(selectMovementMutationError);

    const load = useCallback(() => {
        if (tenantSlug) {
            dispatch(fetchMovements({ tenantSlug, filters }));
        }
    }, [dispatch, tenantSlug, filters]);

    useEffect(() => {
        load();
    }, [load]);

    const create = useCallback(async (payload: StockMovementPayload) => {
        return await dispatch(createMovement({ tenantSlug, payload })).unwrap();
    }, [dispatch, tenantSlug]);

    const clearError = useCallback(() => {
        dispatch(clearMovementError());
    }, [dispatch]);

    return { movements, inbound, outbound, neutral, loading, error, meta, mutationLoading, mutationError, load, create, clearError };
};

export const useMovementDetail = (tenantSlug: string, id?: string) => {
    const dispatch = useAppDispatch();
    const movement = useAppSelector(selectMovementDetail);
    const loading = useAppSelector(selectMovementDetailLoading);
    const error = useAppSelector(selectMovementDetailError);

    useEffect(() => {
        if (tenantSlug && id) {
            dispatch(fetchMovementDetail({ tenantSlug, id }));
        }
    }, [dispatch, tenantSlug, id]);

    const reset = useCallback(() => {
        dispatch(resetMovementDetail());
    }, [dispatch]);

    return { movement, loading, error, reset };
};

export const useMovementHistory = (tenantSlug: string, filters: { product: string, warehouse?: string, start?: string, end?: string }) => {
    const dispatch = useAppDispatch();
    const history = useAppSelector(selectMovementHistory);
    const loading = useAppSelector(selectMovementHistoryLoading);
    const error = useAppSelector(selectMovementHistoryError);
    const isEmpty = useAppSelector(selectMovementHistoryEmpty);

    useEffect(() => {
        if (tenantSlug && filters.product) {
            dispatch(fetchMovementHistory({ tenantSlug, filters }));
        }
    }, [dispatch, tenantSlug, filters]);

    return { history, loading, error, isEmpty };
};

export const useBalanceExplanation = (tenantSlug: string, filters: { product: string, warehouse: string }) => {
    const dispatch = useAppDispatch();
    const explanation = useAppSelector(selectBalanceExplanation);
    const loading = useAppSelector(selectBalanceExplanationLoading);
    const error = useAppSelector(selectBalanceExplanationError);

    useEffect(() => {
        if (tenantSlug && filters.product && filters.warehouse) {
            dispatch(fetchBalanceExplanation({ tenantSlug, filters }));
        }
    }, [dispatch, tenantSlug, filters]);

    return { explanation, loading, error };
};