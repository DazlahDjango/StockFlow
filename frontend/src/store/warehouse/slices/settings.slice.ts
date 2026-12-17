import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import type { WarehouseSettings, SettingsUpdatePayload } from "@/types/warehouse";
import settingsService from "@/services/warehouse/settings.service";
import { serializeApiError } from "@/services/warehouse/errors";
import type { SerializableApiError } from "@/services/warehouse/errors";

export const fetchSettings = createAsyncThunk<WarehouseSettings, { slug: string; warehouseId: number | string }, { rejectValue: SerializableApiError }>("warehouse/settings/fetch", async ({ slug, warehouseId }, { rejectWithValue }) => { try { return await settingsService.get(slug, warehouseId); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const updateSettings = createAsyncThunk<WarehouseSettings, { slug: string; warehouseId: number | string; payload: SettingsUpdatePayload }, { rejectValue: SerializableApiError }>("warehouse/settings/update", async ({ slug, warehouseId, payload }, { rejectWithValue }) => { try { return await settingsService.update(slug, warehouseId, payload); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const resetSettings = createAsyncThunk<WarehouseSettings, { slug: string; warehouseId: number | string }, { rejectValue: SerializableApiError }>("warehouse/settings/reset", async ({ slug, warehouseId }, { rejectWithValue }) => { try { return await settingsService.reset(slug, warehouseId); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });

const initialState = { settings: {} } as any;

const settingsSlice = createSlice({
    name: "warehouse/settings",
    initialState,
    reducers: { clearSettingsError: (state, action: any) => { const wId = action.payload; if (state.settings[wId]) state.settings[wId].error = null; } },
    extraReducers: (builder) => {
        builder.addCase(fetchSettings.pending, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; if (!state.settings[wId]) state.settings[wId] = { entity: null, loading: false, submitting: false, error: null }; state.settings[wId].loading = true; state.settings[wId].error = null; });
        builder.addCase(fetchSettings.fulfilled, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.settings[wId] = { ...state.settings[wId], entity: action.payload, loading: false, lastUpdated: Date.now() }; });
        builder.addCase(fetchSettings.rejected, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.settings[wId].loading = false; state.settings[wId].error = action.payload; });

        [updateSettings, resetSettings].forEach((thunk: any) => {
            builder.addCase(thunk.pending, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.settings[wId].submitting = true; state.settings[wId].error = null; });
            builder.addCase(thunk.fulfilled, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.settings[wId] = { ...state.settings[wId], entity: action.payload, submitting: false, lastUpdated: Date.now() }; });
            builder.addCase(thunk.rejected, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.settings[wId].submitting = false; state.settings[wId].error = action.payload; });
        });
    },
});

export const { clearSettingsError } = settingsSlice.actions;
export const settingsReducer = settingsSlice.reducer;