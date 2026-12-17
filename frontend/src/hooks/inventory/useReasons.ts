import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchReasons, fetchReasonDetail, createReason, updateReason, activateReason, deactivateReason, deleteReason, clearReasonError, resetReasonDetail } from "@/store/inventory";
import { selectReasons, selectReasonListLoading, selectReasonListError, selectReasonListMeta, selectReasonDetail, selectReasonDetailLoading, selectReasonDetailError, selectReasonMutationLoading, selectReasonMutationError, selectActiveReasons, selectCustomReasons, selectSystemReasons } from "@/store/inventory";
import type { CreateStockMovementReasonPayload, UpdateStockMovementReasonPayload, MovementType } from "@/types/inventory";

interface ListHookOptions {
    autoLoad?: boolean;
}

export const useReasons = (tenantSlug: string, filters?: Record<string, unknown>, options: ListHookOptions = {}) => {
    const dispatch = useAppDispatch();
    const autoLoad = options.autoLoad ?? true;
    const reasons = useAppSelector(selectReasons);
    const loading = useAppSelector(selectReasonListLoading);
    const error = useAppSelector(selectReasonListError);
    const meta = useAppSelector(selectReasonListMeta);
    const activeReasons = useAppSelector(selectActiveReasons);
    const systemReasons = useAppSelector(selectSystemReasons);
    const customReasons = useAppSelector(selectCustomReasons);
    const mutationLoading = useAppSelector(selectReasonMutationLoading);
    const mutationError = useAppSelector(selectReasonMutationError);

    const load = useCallback(() => {
        if (!tenantSlug) return undefined;
        return dispatch(fetchReasons({ tenantSlug, filters }));
    }, [dispatch, tenantSlug, filters]);

    useEffect(() => {
        if (autoLoad) load();
    }, [autoLoad, load]);

    const getById = useCallback((id: string) => {
        return reasons.find((r) => r.id === id) ?? null;
    }, [reasons]);

    const getByMovementType = useCallback((type: MovementType) => {
        return reasons.filter((r) => r.movement_type === type);
    }, [reasons]);

    const create = useCallback(async (payload: CreateStockMovementReasonPayload) => {
        return await dispatch(createReason({ tenantSlug, payload })).unwrap();
    }, [dispatch, tenantSlug]);

    const update = useCallback(async (id: string, payload: UpdateStockMovementReasonPayload) => {
        return await dispatch(updateReason({ tenantSlug, id, payload })).unwrap();
    }, [dispatch, tenantSlug]);

    const activate = useCallback(async (id: string) => {
        return await dispatch(activateReason({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const deactivate = useCallback(async (id: string) => {
        return await dispatch(deactivateReason({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const remove = useCallback(async (id: string) => {
        return await dispatch(deleteReason({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const clearError = useCallback(() => {
        dispatch(clearReasonError());
    }, [dispatch]);

    return {
        reasons,
        activeReasons,
        systemReasons,
        customReasons,
        loading,
        error,
        meta,
        mutationLoading,
        mutationError,
        load,
        getById,
        getByMovementType,
        create,
        update,
        activate,
        deactivate,
        remove,
        clearError,
    };
};

export const useReasonDetail = (tenantSlug: string, id?: string) => {
    const dispatch = useAppDispatch();
    const reason = useAppSelector(selectReasonDetail);
    const loading = useAppSelector(selectReasonDetailLoading);
    const error = useAppSelector(selectReasonDetailError);

    useEffect(() => {
        if (tenantSlug && id) {
            dispatch(fetchReasonDetail({ tenantSlug, id }));
        }
    }, [dispatch, tenantSlug, id]);

    const reset = useCallback(() => {
        dispatch(resetReasonDetail());
    }, [dispatch]);

    return { reason, loading, error, reset };
};