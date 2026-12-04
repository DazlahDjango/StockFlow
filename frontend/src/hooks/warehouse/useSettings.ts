import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchSettings, updateSettings, resetSettings } from "@/store/warehouse/slices/settings.slice";
import { selectSettingsEntity, selectSettingsLoading, selectSettingsSubmitting, selectSettingsError } from "@/store/warehouse/selectors/settings.selectors";
import type { SettingsUpdatePayload } from "@/types/warehouse";

export const useSettings = (slug: string, warehouseId: number | string, autoFetch = true) => {
    const dispatch = useAppDispatch();
    const entity = useAppSelector(state => selectSettingsEntity(state, warehouseId));
    const loading = useAppSelector(state => selectSettingsLoading(state, warehouseId));
    const submitting = useAppSelector(state => selectSettingsSubmitting(state, warehouseId));
    const error = useAppSelector(state => selectSettingsError(state, warehouseId));

    const fetch = useCallback(() => dispatch(fetchSettings({ slug, warehouseId })).unwrap(), [dispatch, slug, warehouseId]);
    const update = useCallback((payload: SettingsUpdatePayload) => dispatch(updateSettings({ slug, warehouseId, payload })).unwrap(), [dispatch, slug, warehouseId]);
    const reset = useCallback(() => dispatch(resetSettings({ slug, warehouseId })).unwrap(), [dispatch, slug, warehouseId]);

    useEffect(() => {
        if (autoFetch && slug && warehouseId) fetch();
    }, [autoFetch, slug, warehouseId, fetch]);

    return { entity, loading, submitting, error, fetch, update, reset };
};