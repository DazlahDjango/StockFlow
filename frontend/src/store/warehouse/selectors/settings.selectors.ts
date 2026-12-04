import type { RootState } from "@/store";
import { selectLoading, selectSubmitting, selectError } from "./base.selectors";

const selectSettingsState = (state: RootState) => state.warehouse.settings;

export const selectSettingsEntity = (state: RootState, warehouseId: number | string) => selectSettingsState(state).settings[warehouseId]?.entity || null;
export const selectSettingsLoading = (state: RootState, warehouseId: number | string) => selectLoading(selectSettingsState(state).settings[warehouseId] || { loading: false, submitting: false, error: null, lastUpdated: null } as any);
export const selectSettingsSubmitting = (state: RootState, warehouseId: number | string) => selectSubmitting(selectSettingsState(state).settings[warehouseId] || { loading: false, submitting: false, error: null, lastUpdated: null } as any);
export const selectSettingsError = (state: RootState, warehouseId: number | string) => selectError(selectSettingsState(state).settings[warehouseId] || { loading: false, submitting: false, error: null, lastUpdated: null } as any);