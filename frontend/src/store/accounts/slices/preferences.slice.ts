import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { preferencesService } from "@/services/accounts/preferences.service";
import { ApiError } from "@/services/accounts";
import type { UserPreferencesUpdatePayload } from "@/types/accounts";
import type { AccountsState } from "../types";

type PrefsSliceState = AccountsState["preferences"];

const initialState: PrefsSliceState = { entity: null, loading: false, submitting: false, error: null, lastUpdated: null };

export const fetchPreferencesThunk = createAsyncThunk(
    "accounts/preferences/fetch",
    async ({ tenantSlug }: { tenantSlug: string }, { rejectWithValue }) => {
        try { return await preferencesService.getMe(tenantSlug); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const updatePreferencesThunk = createAsyncThunk(
    "accounts/preferences/update",
    async ({ tenantSlug, payload }: { tenantSlug: string; payload: UserPreferencesUpdatePayload }, { rejectWithValue }) => {
        try { return await preferencesService.updateMe(tenantSlug, payload); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const resetPreferencesThunk = createAsyncThunk(
    "accounts/preferences/reset",
    async ({ tenantSlug }: { tenantSlug: string }, { rejectWithValue }) => {
        try { return await preferencesService.resetToDefaults(tenantSlug); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

const preferencesSlice = createSlice({
    name: "accounts/preferences",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder.addCase(fetchPreferencesThunk.pending, (s) => { s.loading = true; s.error = null; });
        builder.addCase(fetchPreferencesThunk.fulfilled, (s, a) => { s.loading = false; s.entity = a.payload; });
        builder.addCase(fetchPreferencesThunk.rejected, (s, a) => { s.loading = false; s.error = a.payload; });

        builder.addCase(updatePreferencesThunk.fulfilled, (s, a) => { s.entity = a.payload; });
        builder.addCase(resetPreferencesThunk.fulfilled, (s, a) => { s.entity = a.payload; });
    },
});

export const preferencesReducer = preferencesSlice.reducer;