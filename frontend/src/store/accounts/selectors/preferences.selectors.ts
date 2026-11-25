import type { RootState } from "@/store";
import { selectEntity, selectLoading, selectSubmitting, selectError } from "./base.selectors";

const selectPrefsState = (state: RootState) => state.accounts.preferences;

export const selectPreferences = (state: RootState) => selectEntity(selectPrefsState(state));

export const selectPrefsLoading = (state: RootState) => selectLoading(selectPrefsState(state));
export const selectPrefsSubmitting = (state: RootState) => selectSubmitting(selectPrefsState(state));
export const selectPrefsError = (state: RootState) => selectError(selectPrefsState(state));

// Derived
export const selectNotificationChannels = (state: RootState) => selectPreferences(state)?.enabled_channels ?? [];
export const selectNotificationCategories = (state: RootState) => selectPreferences(state)?.enabled_categories ?? [];
export const selectTheme = (state: RootState) => selectPreferences(state)?.theme ?? "system";