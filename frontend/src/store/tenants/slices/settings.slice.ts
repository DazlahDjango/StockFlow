import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import type { ResetSettingsDto, TenantSettings, UpdateSettingsDto } from "../../../types/tenants";
import { getSettings, resetSettings, updateSettings } from "../../../services/tenants";
import { initialAsync, normalizeError } from "./thunk.helpers";

export type SettingsState = {
    current: TenantSettings | null;
    status: "idle" | "loading" | "success" | "error";
    error: string | null;
};

const initialState: SettingsState = { current: null, ...initialAsync };

export const fetchSettings = createAsyncThunk<TenantSettings, string, { rejectValue: string }>(
    "tenants/settings/fetch",
    async (slug, { rejectWithValue }) => {
        try {
            return await getSettings(slug);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const updateSettingsThunk = createAsyncThunk<TenantSettings, { slug: string; payload: UpdateSettingsDto }, { rejectValue: string }>(
    "tenants/settings/update",
    async ({ slug, payload }, { rejectWithValue }) => {
        try {
            return await updateSettings(slug, payload);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const resetSettingsThunk = createAsyncThunk<TenantSettings, { slug: string; payload?: ResetSettingsDto }, { rejectValue: string }>(
    "tenants/settings/reset",
    async ({ slug, payload }, { rejectWithValue }) => {
        try {
            return await resetSettings(slug, payload ?? {});
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

const settingsSlice = createSlice({
    name: "tenants/settings",
    initialState,
    reducers: {
        clearSettingsError: (state) => {
            state.error = null;
        },
        clearSettings: (state) => {
            state.current = null;
            state.status = "idle";
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchSettings.pending, (state) => {
                state.status = "loading";
                state.error = null;
            })
            .addCase(fetchSettings.fulfilled, (state, action) => {
                state.status = "success";
                state.current = action.payload;
            })
            .addCase(fetchSettings.rejected, (state, action) => {
                state.status = "error";
                state.error = action.payload ?? "Failed to load settings";
            })
            .addCase(updateSettingsThunk.fulfilled, (state, action) => {
                state.current = action.payload;
            })
            .addCase(updateSettingsThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to update settings";
            })
            .addCase(resetSettingsThunk.fulfilled, (state, action) => {
                state.current = action.payload;
            })
            .addCase(resetSettingsThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to reset settings";
            });
    },
});

export const { clearSettingsError, clearSettings } = settingsSlice.actions;
export default settingsSlice.reducer;