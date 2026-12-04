import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchCapacities, fetchCapacityUtilization, createCapacity, updateCapacityLimit, enableCapacity, disableCapacity } from "@/store/warehouse/slices/capacity.slice";
import { selectCapacityList, selectCapacityListLoading, selectCapacityListError, selectCapacitySubmitting, selectCapacityUtilization, selectCapacityUtilizationLoading } from "@/store/warehouse/selectors/capacity.selectors";
import type { CapacityCreatePayload, CapacityUpdateLimitPayload } from "@/types/warehouse";
import type { CapacityListParams } from "@/services/warehouse/capacity.service";

export const useCapacities = (slug: string, warehouseId: number | string, autoFetch = true) => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(state => selectCapacityList(state, warehouseId));
    const loading = useAppSelector(state => selectCapacityListLoading(state, warehouseId));
    const submitting = useAppSelector(state => selectCapacitySubmitting(state, warehouseId));
    const error = useAppSelector(state => selectCapacityListError(state, warehouseId));

    const fetch = useCallback((params?: CapacityListParams) => {
        return dispatch(fetchCapacities({ slug, warehouseId, params })).unwrap();
    }, [dispatch, slug, warehouseId]);

    useEffect(() => {
        if (autoFetch && slug && warehouseId) fetch();
    }, [autoFetch, slug, warehouseId, fetch]);

    const create = useCallback((payload: CapacityCreatePayload) => dispatch(createCapacity({ slug, warehouseId, payload })).unwrap(), [dispatch, slug, warehouseId]);
    const updateLimit = useCallback((id: number | string, payload: CapacityUpdateLimitPayload) => dispatch(updateCapacityLimit({ slug, warehouseId, id, payload })).unwrap(), [dispatch, slug, warehouseId]);
    const enable = useCallback((id: number | string) => dispatch(enableCapacity({ slug, warehouseId, id })).unwrap(), [dispatch, slug, warehouseId]);
    const disable = useCallback((id: number | string) => dispatch(disableCapacity({ slug, warehouseId, id })).unwrap(), [dispatch, slug, warehouseId]);

    return { items, loading, submitting, error, fetch, create, updateLimit, enable, disable };
};

export const useCapacityUtilization = (slug: string, warehouseId: number | string, autoFetch = true) => {
    const dispatch = useAppDispatch();
    const data = useAppSelector(state => selectCapacityUtilization(state, warehouseId));
    const loading = useAppSelector(state => selectCapacityUtilizationLoading(state, warehouseId));

    const fetch = useCallback(() => dispatch(fetchCapacityUtilization({ slug, warehouseId })).unwrap(), [dispatch, slug, warehouseId]);

    useEffect(() => {
        if (autoFetch && slug && warehouseId) fetch();
    }, [autoFetch, slug, warehouseId, fetch]);

    return { data, loading, fetch };
};