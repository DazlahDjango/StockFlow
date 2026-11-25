import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store";
import {
    fetchPreferencesThunk,
    updatePreferencesThunk,
    resetPreferencesThunk,
    selectPreferences,
    selectPrefsLoading,
    selectPrefsSubmitting,
    selectPrefsError
} from "@/store/accounts";
import type { UserPreferencesUpdatePayload } from "@/types/accounts";

export const usePreferences = () => {
    const dispatch = useAppDispatch();

    const preferences = useAppSelector(selectPreferences);
    const loading = useAppSelector(selectPrefsLoading);
    const submitting = useAppSelector(selectPrefsSubmitting);
    const error = useAppSelector(selectPrefsError);

    const getPreferences = useCallback((tenantSlug: string) => {
        return dispatch(fetchPreferencesThunk({ tenantSlug })).unwrap();
    }, [dispatch]);

    const updatePreferences = useCallback((tenantSlug: string, payload: UserPreferencesUpdatePayload) => {
        return dispatch(updatePreferencesThunk({ tenantSlug, payload })).unwrap();
    }, [dispatch]);

    const resetPreferences = useCallback((tenantSlug: string) => {
        return dispatch(resetPreferencesThunk({ tenantSlug })).unwrap();
    }, [dispatch]);

    return {
        preferences, loading, submitting, error,
        getPreferences, updatePreferences, resetPreferences
    };
};

export default usePreferences;