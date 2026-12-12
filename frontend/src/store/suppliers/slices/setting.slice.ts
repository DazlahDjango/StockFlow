// frontend/src/store/suppliers/slices/setting.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { settingService } from "@/services/suppliers";
import type { SupplierSetting, SupplierSettingDetailResponse, SupplierSettingKey, SupplierSettingUpdatePayload, SupplierSettingBulkUpdatePayload } from "@/types/suppliers";
import type { SettingState } from "../types";

const initialState: SettingState = { items: [], detail: null, loading: false, error: null, lastUpdated: null };

export const fetchSettings = createAsyncThunk("suppliers/settings/fetchList", async ({ tenantSlug, signal }: { tenantSlug: string; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await settingService.list(tenantSlug, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const fetchSettingDetail = createAsyncThunk("suppliers/settings/fetchDetail", async ({ tenantSlug, key, signal }: { tenantSlug: string; key: SupplierSettingKey; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await settingService.get(tenantSlug, key, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const setSettingValue = createAsyncThunk("suppliers/settings/setValue", async ({ tenantSlug, key, payload }: { tenantSlug: string; key: SupplierSettingKey; payload: SupplierSettingUpdatePayload }, { rejectWithValue }) => {
    try { return await settingService.setValue(tenantSlug, key, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const resetSettingValue = createAsyncThunk("suppliers/settings/resetValue", async ({ tenantSlug, key }: { tenantSlug: string; key: SupplierSettingKey }, { rejectWithValue }) => {
    try { return await settingService.resetValue(tenantSlug, key); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const bulkSetSettings = createAsyncThunk("suppliers/settings/bulkSet", async ({ tenantSlug, payload }: { tenantSlug: string; payload: SupplierSettingBulkUpdatePayload }, { rejectWithValue }) => {
    try { return await settingService.bulkSet(tenantSlug, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const resetAllSettings = createAsyncThunk("suppliers/settings/resetAll", async ({ tenantSlug }: { tenantSlug: string }, { rejectWithValue }) => {
    try { return await settingService.resetAll(tenantSlug); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const ensureDefaultSettings = createAsyncThunk("suppliers/settings/ensureDefaults", async ({ tenantSlug }: { tenantSlug: string }, { rejectWithValue }) => {
    try { return await settingService.ensureDefaults(tenantSlug); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const settingSlice = createSlice({
    name: "suppliers/settings",
    initialState,
    reducers: { resetSettingState: () => initialState },
    extraReducers: (builder) => {
        builder.addCase(fetchSettings.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(fetchSettings.fulfilled, (state, action) => { state.loading = false; state.items = action.payload as never; state.lastUpdated = Date.now(); });
        builder.addCase(fetchSettings.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });

        builder.addCase(fetchSettingDetail.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(fetchSettingDetail.fulfilled, (state, action) => { state.loading = false; state.detail = action.payload as SupplierSettingDetailResponse; });
        builder.addCase(fetchSettingDetail.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });

        const handleListActions = (thunk: any) => {
            builder.addCase(thunk.pending, (state: SettingState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: SettingState, action: any) => { state.loading = false; state.items = action.payload as never; });
            builder.addCase(thunk.rejected, (state: SettingState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };

        const handleDetailAction = (thunk: any) => {
            builder.addCase(thunk.pending, (state: SettingState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: SettingState, action: any) => {
                state.loading = false;
                const index = state.items.findIndex((item) => item.key === (action.payload as SupplierSetting).key);
                if (index >= 0) state.items[index] = action.payload as never;
            });
            builder.addCase(thunk.rejected, (state: SettingState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };

        handleDetailAction(setSettingValue);
        handleDetailAction(resetSettingValue);
        handleListActions(bulkSetSettings);
        handleListActions(resetAllSettings);
        handleListActions(ensureDefaultSettings);
    },
});
export const { resetSettingState } = settingSlice.actions;
export default settingSlice.reducer;