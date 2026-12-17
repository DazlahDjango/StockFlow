import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import type { Location, LocationCreatePayload, LocationUpdatePayload, LocationTreeResponse, LocationDefaultsResponse } from "@/types/warehouse";
import type { LocationListParams } from "@/services/warehouse/location.service";
import locationService from "@/services/warehouse/location.service";
import { serializeApiError } from "@/services/warehouse/errors";
import type { SerializableApiError } from "@/services/warehouse/errors";

export const fetchLocations = createAsyncThunk<{ items: Location[]; pagination: any }, { slug: string; warehouseId: number | string; params?: LocationListParams }, { rejectValue: SerializableApiError }>("warehouse/location/list/fetch", async ({ slug, warehouseId, params }, { rejectWithValue }) => { try { return await locationService.list(slug, warehouseId, params); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const fetchLocationTree = createAsyncThunk<LocationTreeResponse[], { slug: string; warehouseId: number | string }, { rejectValue: SerializableApiError }>("warehouse/location/tree/fetch", async ({ slug, warehouseId }, { rejectWithValue }) => { try { return await locationService.tree(slug, warehouseId); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const fetchLocationDefaults = createAsyncThunk<LocationDefaultsResponse, { slug: string; warehouseId: number | string }, { rejectValue: SerializableApiError }>("warehouse/location/defaults/fetch", async ({ slug, warehouseId }, { rejectWithValue }) => { try { return await locationService.defaults(slug, warehouseId); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const createLocation = createAsyncThunk<Location, { slug: string; warehouseId: number | string; payload: LocationCreatePayload }, { rejectValue: SerializableApiError }>("warehouse/location/create", async ({ slug, warehouseId, payload }, { rejectWithValue }) => { try { return await locationService.create(slug, warehouseId, payload); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const updateLocation = createAsyncThunk<Location, { slug: string; warehouseId: number | string; id: number | string; payload: LocationUpdatePayload }, { rejectValue: SerializableApiError }>("warehouse/location/update", async ({ slug, warehouseId, id, payload }, { rejectWithValue }) => { try { return await locationService.patch(slug, warehouseId, id, payload); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const moveLocation = createAsyncThunk<Location, { slug: string; warehouseId: number | string; id: number | string; parentId: number | null }, { rejectValue: SerializableApiError }>("warehouse/location/move", async ({ slug, warehouseId, id, parentId }, { rejectWithValue }) => { try { return await locationService.move(slug, warehouseId, id, parentId); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const setLocationDefault = createAsyncThunk<Location, { slug: string; warehouseId: number | string; id: number | string; flag: string; value: boolean }, { rejectValue: SerializableApiError }>("warehouse/location/setDefault", async ({ slug, warehouseId, id, flag, value }, { rejectWithValue }) => { try { return await locationService.setDefault(slug, warehouseId, id, flag, value); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });

const initialState = { locations: {}, location: {}, locationTree: {}, locationDefaults: {} } as any;

const locationSlice = createSlice({
    name: "warehouse/location",
    initialState,
    reducers: { clearLocationError: (state, action: any) => { const wId = action.payload; if (state.locations[wId]) state.locations[wId].error = null; } },
    extraReducers: (builder) => {
        builder.addCase(fetchLocations.pending, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; if (!state.locations[wId]) state.locations[wId] = { items: [], pagination: {}, loading: false, error: null }; state.locations[wId].loading = true; state.locations[wId].error = null; });
        builder.addCase(fetchLocations.fulfilled, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.locations[wId] = { ...state.locations[wId], items: action.payload.items, pagination: action.payload.pagination, loading: false, lastUpdated: Date.now() }; });
        builder.addCase(fetchLocations.rejected, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.locations[wId].loading = false; state.locations[wId].error = action.payload; });

        builder.addCase(fetchLocationTree.pending, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; if (!state.locationTree[wId]) state.locationTree[wId] = { data: [], loading: false, error: null }; state.locationTree[wId].loading = true; state.locationTree[wId].error = null; });
        builder.addCase(fetchLocationTree.fulfilled, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.locationTree[wId] = { data: action.payload, loading: false, lastUpdated: Date.now(), error: null }; });
        builder.addCase(fetchLocationTree.rejected, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.locationTree[wId].loading = false; state.locationTree[wId].error = action.payload; });

        builder.addCase(fetchLocationDefaults.pending, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; if (!state.locationDefaults[wId]) state.locationDefaults[wId] = { data: null, loading: false, error: null }; state.locationDefaults[wId].loading = true; });
        builder.addCase(fetchLocationDefaults.fulfilled, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.locationDefaults[wId] = { data: action.payload, loading: false, lastUpdated: Date.now(), error: null }; });
        builder.addCase(fetchLocationDefaults.rejected, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.locationDefaults[wId].loading = false; state.locationDefaults[wId].error = action.payload; });

        [createLocation, updateLocation, moveLocation, setLocationDefault].forEach((thunk: any) => {
            builder.addCase(thunk.pending, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; if (!state.location[`${wId}-form`]) state.location[`${wId}-form`] = { submitting: false, error: null }; state.location[`${wId}-form`].submitting = true; state.location[`${wId}-form`].error = null; });
            builder.addCase(thunk.fulfilled, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.location[`${wId}-form`].submitting = false; if (state.locations[wId] && state.locations[wId].items) { const idx = state.locations[wId].items.findIndex((l: any) => l.id === action.payload.id); if (idx !== -1) state.locations[wId].items[idx] = action.payload; else state.locations[wId].items.push(action.payload); } });
            builder.addCase(thunk.rejected, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.location[`${wId}-form`].submitting = false; state.location[`${wId}-form`].error = action.payload; });
        });
    },
});

export const { clearLocationError } = locationSlice.actions;
export const locationReducer = locationSlice.reducer;