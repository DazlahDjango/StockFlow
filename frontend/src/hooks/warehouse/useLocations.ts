import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchLocations, fetchLocationTree, fetchLocationDefaults, createLocation, updateLocation, moveLocation, setLocationDefault } from "@/store/warehouse/slices/location.slice";
import { selectLocationList, selectLocationEntity, selectLocationListLoading, selectLocationEntityLoading, selectLocationSubmitting, selectLocationListError, selectLocationTreeData, selectLocationTreeLoading, selectLocationDefaults, selectLocationDefaultsLoading } from "@/store/warehouse/selectors/location.selectors";
import type { LocationCreatePayload, LocationUpdatePayload } from "@/types/warehouse";
import type { LocationListParams } from "@/services/warehouse/location.service";

export const useLocations = (slug: string, warehouseId: number | string, autoFetch = true) => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(state => selectLocationList(state, warehouseId));
    const loading = useAppSelector(state => selectLocationListLoading(state, warehouseId));
    const error = useAppSelector(state => selectLocationListError(state, warehouseId));

    const fetch = useCallback((params?: LocationListParams) => {
        return dispatch(fetchLocations({ slug, warehouseId, params })).unwrap();
    }, [dispatch, slug, warehouseId]);

    useEffect(() => {
        if (autoFetch && slug && warehouseId) fetch();
    }, [autoFetch, slug, warehouseId, fetch]);

    return { items, loading, error, fetch };
};

export const useLocation = (slug: string, warehouseId: number | string, locationId?: number | string) => {
    const dispatch = useAppDispatch();
    const entity = useAppSelector(state => locationId ? selectLocationEntity(state, warehouseId, locationId) : null);
    const loading = useAppSelector(state => locationId ? selectLocationEntityLoading(state, warehouseId, locationId) : false);
    const submitting = useAppSelector(state => selectLocationSubmitting(state, warehouseId, locationId));
    const error = useAppSelector(state => selectLocationListError(state, warehouseId));

    const create = useCallback((payload: LocationCreatePayload) => dispatch(createLocation({ slug, warehouseId, payload })).unwrap(), [dispatch, slug, warehouseId]);
    const update = useCallback((payload: LocationUpdatePayload) => locationId ? dispatch(updateLocation({ slug, warehouseId, id: locationId, payload })).unwrap() : Promise.reject("Missing ID"), [dispatch, slug, warehouseId, locationId]);
    const move = useCallback((parentId: number | null) => locationId ? dispatch(moveLocation({ slug, warehouseId, id: locationId, parentId })).unwrap() : Promise.reject("Missing ID"), [dispatch, slug, warehouseId, locationId]);
    const setDefault = useCallback((flag: string, value: boolean) => locationId ? dispatch(setLocationDefault({ slug, warehouseId, id: locationId, flag, value })).unwrap() : Promise.reject("Missing ID"), [dispatch, slug, warehouseId, locationId]);

    return { entity, loading, submitting, error, create, update, move, setDefault };
};

export const useLocationTree = (slug: string, warehouseId: number | string, autoFetch = true) => {
    const dispatch = useAppDispatch();
    const data = useAppSelector(state => selectLocationTreeData(state, warehouseId));
    const loading = useAppSelector(state => selectLocationTreeLoading(state, warehouseId));

    const fetch = useCallback(() => dispatch(fetchLocationTree({ slug, warehouseId })).unwrap(), [dispatch, slug, warehouseId]);

    useEffect(() => {
        if (autoFetch && slug && warehouseId) fetch();
    }, [autoFetch, slug, warehouseId, fetch]);

    return { data, loading, fetch };
};

export const useLocationDefaults = (slug: string, warehouseId: number | string, autoFetch = true) => {
    const dispatch = useAppDispatch();
    const data = useAppSelector(state => selectLocationDefaults(state, warehouseId));
    const loading = useAppSelector(state => selectLocationDefaultsLoading(state, warehouseId));

    const fetch = useCallback(() => dispatch(fetchLocationDefaults({ slug, warehouseId })).unwrap(), [dispatch, slug, warehouseId]);

    useEffect(() => {
        if (autoFetch && slug && warehouseId) fetch();
    }, [autoFetch, slug, warehouseId, fetch]);

    return { data, loading, fetch };
};