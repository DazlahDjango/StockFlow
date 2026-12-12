// frontend/src/hooks/suppliers/useSupplierSettings.ts

import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchSettings, fetchSettingDetail, setSettingValue, resetSettingValue, bulkSetSettings,
    resetAllSettings, ensureDefaultSettings, resetSettingState,
    selectSettingItems, selectSettingDetail, selectSettingLoading, selectSettingError
} from "@/store/suppliers";
import type { SupplierSettingKey, SupplierSettingUpdatePayload, SupplierSettingBulkUpdatePayload } from "@/types/suppliers";

export const useSupplierSettings = (tenantSlug: string) => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectSettingItems);
    const detail = useAppSelector(selectSettingDetail);
    const loading = useAppSelector(selectSettingLoading);
    const error = useAppSelector(selectSettingError);

    useEffect(() => {
        dispatch(fetchSettings({ tenantSlug }));
        return () => { dispatch(resetSettingState()); };
    }, [dispatch, tenantSlug]);

    const get = useCallback((key: SupplierSettingKey, signal?: AbortSignal) => dispatch(fetchSettingDetail({ tenantSlug, key, signal })).unwrap(), [dispatch, tenantSlug]);
    const setValue = useCallback((key: SupplierSettingKey, payload: SupplierSettingUpdatePayload) => dispatch(setSettingValue({ tenantSlug, key, payload })).unwrap(), [dispatch, tenantSlug]);
    const resetValue = useCallback((key: SupplierSettingKey) => dispatch(resetSettingValue({ tenantSlug, key })).unwrap(), [dispatch, tenantSlug]);
    const bulkSet = useCallback((payload: SupplierSettingBulkUpdatePayload) => dispatch(bulkSetSettings({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const resetAll = useCallback(() => dispatch(resetAllSettings({ tenantSlug })).unwrap(), [dispatch, tenantSlug]);
    const ensureDefaults = useCallback(() => dispatch(ensureDefaultSettings({ tenantSlug })).unwrap(), [dispatch, tenantSlug]);

    return { items, detail, loading, error, get, setValue, resetValue, bulkSet, resetAll, ensureDefaults };
};