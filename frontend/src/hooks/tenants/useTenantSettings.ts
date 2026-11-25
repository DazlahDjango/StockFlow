import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    clearSettings,
    clearSettingsError,
    fetchSettings,
    resetSettingsThunk,
    updateSettingsThunk,
} from "@/store/tenants";
import {
    selectAllowNegativeStock,
    selectDefaultWarehouseCode,
    selectPoApprovalThreshold,
    selectRequirePoApproval,
    selectRequireStockAdjustmentReason,
    selectSettingsError,
    selectSettingsIsLoading,
    selectSettingsStatus,
    selectTenantCurrency,
    selectTenantLocale,
    selectTenantSettings,
    selectTenantTimezone,
} from "@/store/tenants/selectors";
import type { ResetSettingsDto, UpdateSettingsDto } from "@/types/tenants";

export const useTenantSettings = () => {
    const dispatch = useAppDispatch();
    const settings = useAppSelector(selectTenantSettings);
    const allowNegativeStock = useAppSelector(selectAllowNegativeStock);
    const requirePoApproval = useAppSelector(selectRequirePoApproval);
    const requireStockAdjustmentReason = useAppSelector(selectRequireStockAdjustmentReason);
    const defaultWarehouseCode = useAppSelector(selectDefaultWarehouseCode);
    const poApprovalThreshold = useAppSelector(selectPoApprovalThreshold);
    const currency = useAppSelector(selectTenantCurrency);
    const timezone = useAppSelector(selectTenantTimezone);
    const locale = useAppSelector(selectTenantLocale);
    const status = useAppSelector(selectSettingsStatus);
    const error = useAppSelector(selectSettingsError);
    const isLoading = useAppSelector(selectSettingsIsLoading);
    const load = useCallback((slug: string) => dispatch(fetchSettings(slug)).unwrap(), [dispatch]);
    const update = useCallback((slug: string, payload: UpdateSettingsDto) => dispatch(updateSettingsThunk({ slug, payload })).unwrap(), [dispatch]);
    const reset = useCallback((slug: string, payload?: ResetSettingsDto) => dispatch(resetSettingsThunk({ slug, payload })).unwrap(), [dispatch]);
    const clear = useCallback(() => dispatch(clearSettings()), [dispatch]);
    const clearError = useCallback(() => dispatch(clearSettingsError()), [dispatch]);

    return {
        data: {
            settings,
            allowNegativeStock,
            requirePoApproval,
            requireStockAdjustmentReason,
            defaultWarehouseCode,
            poApprovalThreshold,
            currency,
            timezone,
            locale,
        },
        status,
        error,
        isLoading,
        actions: { load, update, reset, clear, clearError },
    };
};