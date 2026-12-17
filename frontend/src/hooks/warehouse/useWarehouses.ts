import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchWarehouses, fetchWarehouse, createWarehouse, updateWarehouse, deleteWarehouse, activateWarehouse, deactivateWarehouse, suspendWarehouse, resumeWarehouse, archiveWarehouse, restoreWarehouse, setDefaultWarehouse, unsetDefaultWarehouse } from "@/store/warehouse/slices/warehouse.slice";
import { selectWarehouseList, selectWarehouseEntity, selectWarehouseListLoading, selectWarehouseEntityLoading, selectWarehouseSubmitting, selectWarehouseListError, selectWarehouseEntityError } from "@/store/warehouse/selectors/warehouse.selectors";
import type { Warehouse, WarehouseCreatePayload, WarehouseUpdatePayload } from "@/types/warehouse";
import type { WarehouseListParams } from "@/services/warehouse/warehouse.service";

export const useWarehouses = (slug: string, autoFetch = true) => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectWarehouseList) as Warehouse[];
    const loading = useAppSelector(selectWarehouseListLoading);
    const error = useAppSelector(selectWarehouseListError);

    const fetch = useCallback((params?: WarehouseListParams) => {
        return dispatch(fetchWarehouses({ slug, params })).unwrap();
    }, [dispatch, slug]);

    useEffect(() => {
        if (autoFetch && slug) {
            dispatch(fetchWarehouses({ slug }));
        }
    }, [autoFetch, dispatch, slug]);

    return { items, loading, error, fetch };
};

export const useWarehouse = (slug: string, id?: number | string) => {
    const dispatch = useAppDispatch();
    const entity = useAppSelector(selectWarehouseEntity);
    const loading = useAppSelector(selectWarehouseEntityLoading);
    const submitting = useAppSelector(selectWarehouseSubmitting);
    const error = useAppSelector(selectWarehouseEntityError);

    const fetch = useCallback(() => {
        if (!id) return Promise.resolve();
        return dispatch(fetchWarehouse({ slug, id })).unwrap();
    }, [dispatch, slug, id]);

    useEffect(() => {
        if (id) {
            dispatch(fetchWarehouse({ slug, id }));
        }
    }, [dispatch, id, slug]);

    return {
        entity, loading, submitting, error, fetch,
        create: (payload: WarehouseCreatePayload) => dispatch(createWarehouse({ slug, payload })).unwrap(),
        update: (payload: WarehouseUpdatePayload) => id ? dispatch(updateWarehouse({ slug, id, payload })).unwrap() : Promise.reject("Missing ID"),
        delete: () => id ? dispatch(deleteWarehouse({ slug, id })).unwrap() : Promise.reject("Missing ID"),
        activate: () => id ? dispatch(activateWarehouse({ slug, id })).unwrap() : Promise.reject("Missing ID"),
        deactivate: () => id ? dispatch(deactivateWarehouse({ slug, id })).unwrap() : Promise.reject("Missing ID"),
        suspend: () => id ? dispatch(suspendWarehouse({ slug, id })).unwrap() : Promise.reject("Missing ID"),
        resume: () => id ? dispatch(resumeWarehouse({ slug, id })).unwrap() : Promise.reject("Missing ID"),
        archive: (reason?: string) => id ? dispatch(archiveWarehouse({ slug, id, reason })).unwrap() : Promise.reject("Missing ID"),
        restore: () => id ? dispatch(restoreWarehouse({ slug, id })).unwrap() : Promise.reject("Missing ID"),
        setDefault: () => id ? dispatch(setDefaultWarehouse({ slug, id })).unwrap() : Promise.reject("Missing ID"),
        unsetDefault: () => id ? dispatch(unsetDefaultWarehouse({ slug, id })).unwrap() : Promise.reject("Missing ID"),
    };
};