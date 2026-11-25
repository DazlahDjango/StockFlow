import type { RootState } from "../../store";
import type { TenantSettings } from "../../../types/tenants";

export const selectSettingsState = (state: RootState) => state.tenants.settings;

export const selectTenantSettings = (state: RootState): TenantSettings | null => selectSettingsState(state).current;

export const selectSettingsStatus = (state: RootState) => selectSettingsState(state).status;

export const selectSettingsError = (state: RootState): string | null => selectSettingsState(state).error;

export const selectSettingsIsLoading = (state: RootState): boolean => selectSettingsState(state).status === "loading";

export const selectAllowNegativeStock = (state: RootState): boolean => selectTenantSettings(state)?.allow_negative_stock ?? false;

export const selectRequirePoApproval = (state: RootState): boolean => selectTenantSettings(state)?.require_po_approval ?? false;

export const selectRequireStockAdjustmentReason = (state: RootState): boolean => selectTenantSettings(state)?.require_stock_adjustment_reason ?? false;

export const selectDefaultWarehouseCode = (state: RootState): string | null => selectTenantSettings(state)?.default_warehouse_code ?? null;

export const selectPoApprovalThreshold = (state: RootState): string | null => selectTenantSettings(state)?.po_approval_threshold ?? null;

export const selectTenantCurrency = (state: RootState): string | null => selectTenantSettings(state)?.currency ?? null;

export const selectTenantTimezone = (state: RootState): string | null => selectTenantSettings(state)?.timezone ?? null;

export const selectTenantLocale = (state: RootState): string | null => selectTenantSettings(state)?.locale ?? null;