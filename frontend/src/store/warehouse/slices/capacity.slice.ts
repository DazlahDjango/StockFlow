import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import type { Capacity, CapacityCreatePayload, CapacityUpdateLimitPayload, CapacityUtilization } from "@/types/warehouse";
import type { CapacityListParams } from "@/services/warehouse/capacity.service";
import capacityService from "@/services/warehouse/capacity.service";
import { serializeApiError } from "@/services/warehouse/errors";
import type { SerializableApiError } from "@/services/warehouse/errors";

export const fetchCapacities = createAsyncThunk<{ items: Capacity[]; pagination: any }, { slug: string; warehouseId: number | string; params?: CapacityListParams }, { rejectValue: SerializableApiError }>("warehouse/capacity/list/fetch", async ({ slug, warehouseId, params }, { rejectWithValue }) => { try { return await capacityService.list(slug, warehouseId, params); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const fetchCapacityUtilization = createAsyncThunk<CapacityUtilization[], { slug: string; warehouseId: number | string }, { rejectValue: SerializableApiError }>("warehouse/capacity/utilization/fetch", async ({ slug, warehouseId }, { rejectWithValue }) => { try { return await capacityService.utilization(slug, warehouseId); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const createCapacity = createAsyncThunk<Capacity, { slug: string; warehouseId: number | string; payload: CapacityCreatePayload }, { rejectValue: SerializableApiError }>("warehouse/capacity/create", async ({ slug, warehouseId, payload }, { rejectWithValue }) => { try { return await capacityService.create(slug, warehouseId, payload); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const updateCapacityLimit = createAsyncThunk<Capacity, { slug: string; warehouseId: number | string; id: number | string; payload: CapacityUpdateLimitPayload }, { rejectValue: SerializableApiError }>("warehouse/capacity/updateLimit", async ({ slug, warehouseId, id, payload }, { rejectWithValue }) => { try { return await capacityService.updateLimit(slug, warehouseId, id, payload); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const enableCapacity = createAsyncThunk<Capacity, { slug: string; warehouseId: number | string; id: number | string }, { rejectValue: SerializableApiError }>("warehouse/capacity/enable", async ({ slug, warehouseId, id }, { rejectWithValue }) => { try { return await capacityService.enable(slug, warehouseId, id); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const disableCapacity = createAsyncThunk<Capacity, { slug: string; warehouseId: number | string; id: number | string }, { rejectValue: SerializableApiError }>("warehouse/capacity/disable", async ({ slug, warehouseId, id }, { rejectWithValue }) => { try { return await capacityService.disable(slug, warehouseId, id); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });

const initialState = { capacities: {}, capacity: {}, capacityUtilization: {} } as any;

const capacitySlice = createSlice({
    name: "warehouse/capacity",
    initialState,
    reducers: { clearCapacityError: (state, action: any) => { const wId = action.payload; if (state.capacities[wId]) state.capacities[wId].error = null; } },
    extraReducers: (builder) => {
        builder.addCase(fetchCapacities.pending, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; if (!state.capacities[wId]) state.capacities[wId] = { items: [], pagination: {}, loading: false, error: null }; state.capacities[wId].loading = true; state.capacities[wId].error = null; });
        builder.addCase(fetchCapacities.fulfilled, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.capacities[wId] = { ...state.capacities[wId], items: action.payload.items, pagination: action.payload.pagination, loading: false, lastUpdated: Date.now() }; });
        builder.addCase(fetchCapacities.rejected, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.capacities[wId].loading = false; state.capacities[wId].error = action.payload; });

        builder.addCase(fetchCapacityUtilization.pending, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; if (!state.capacityUtilization[wId]) state.capacityUtilization[wId] = { data: [], loading: false, error: null }; state.capacityUtilization[wId].loading = true; });
        builder.addCase(fetchCapacityUtilization.fulfilled, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.capacityUtilization[wId] = { data: action.payload, loading: false, lastUpdated: Date.now(), error: null }; });
        builder.addCase(fetchCapacityUtilization.rejected, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.capacityUtilization[wId].loading = false; state.capacityUtilization[wId].error = action.payload; });

        [createCapacity, updateCapacityLimit, enableCapacity, disableCapacity].forEach((thunk: any) => {
            builder.addCase(thunk.pending, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; if (!state.capacity[`${wId}-form`]) state.capacity[`${wId}-form`] = { submitting: false, error: null }; state.capacity[`${wId}-form`].submitting = true; state.capacity[`${wId}-form`].error = null; });
            builder.addCase(thunk.fulfilled, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.capacity[`${wId}-form`].submitting = false; if (state.capacities[wId] && state.capacities[wId].items) { const idx = state.capacities[wId].items.findIndex((c: any) => c.id === action.payload.id); if (idx !== -1) state.capacities[wId].items[idx] = action.payload; else state.capacities[wId].items.push(action.payload); } });
            builder.addCase(thunk.rejected, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.capacity[`${wId}-form`].submitting = false; state.capacity[`${wId}-form`].error = action.payload; });
        });
    },
});

export const { clearCapacityError } = capacitySlice.actions;
export const capacityReducer = capacitySlice.reducer;