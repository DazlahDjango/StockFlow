import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import type { Warehouse, WarehouseCreatePayload, WarehouseUpdatePayload } from "@/types/warehouse";
import type { WarehouseListParams } from "@/services/warehouse/warehouse.service";
import warehouseService from "@/services/warehouse/warehouse.service";
import type { PaginationMeta } from "@/services/warehouse/base.service";
import { serializeApiError } from "@/services/warehouse/errors";
import type { SerializableApiError } from "@/services/warehouse/errors";

export const fetchWarehouses = createAsyncThunk<{ items: Warehouse[]; pagination: PaginationMeta }, { slug: string; params?: WarehouseListParams }, { rejectValue: SerializableApiError }>("warehouse/list/fetch", async ({ slug, params }, { rejectWithValue }) => { try { return await warehouseService.list(slug, params); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const fetchWarehouse = createAsyncThunk<Warehouse, { slug: string; id: number | string }, { rejectValue: SerializableApiError }>("warehouse/detail/fetch", async ({ slug, id }, { rejectWithValue }) => { try { return await warehouseService.get(slug, id); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const createWarehouse = createAsyncThunk<Warehouse, { slug: string; payload: WarehouseCreatePayload }, { rejectValue: SerializableApiError }>("warehouse/create", async ({ slug, payload }, { rejectWithValue }) => { try { return await warehouseService.create(slug, payload); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const updateWarehouse = createAsyncThunk<Warehouse, { slug: string; id: number | string; payload: WarehouseUpdatePayload }, { rejectValue: SerializableApiError }>("warehouse/update", async ({ slug, id, payload }, { rejectWithValue }) => { try { return await warehouseService.patch(slug, id, payload); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const deleteWarehouse = createAsyncThunk<void, { slug: string; id: number | string }, { rejectValue: SerializableApiError }>("warehouse/delete", async ({ slug, id }, { rejectWithValue }) => { try { return await warehouseService.delete(slug, id); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const activateWarehouse = createAsyncThunk<Warehouse, { slug: string; id: number | string }, { rejectValue: SerializableApiError }>("warehouse/activate", async ({ slug, id }, { rejectWithValue }) => { try { return await warehouseService.activate(slug, id); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const deactivateWarehouse = createAsyncThunk<Warehouse, { slug: string; id: number | string }, { rejectValue: SerializableApiError }>("warehouse/deactivate", async ({ slug, id }, { rejectWithValue }) => { try { return await warehouseService.deactivate(slug, id); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const suspendWarehouse = createAsyncThunk<Warehouse, { slug: string; id: number | string }, { rejectValue: SerializableApiError }>("warehouse/suspend", async ({ slug, id }, { rejectWithValue }) => { try { return await warehouseService.suspend(slug, id); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const resumeWarehouse = createAsyncThunk<Warehouse, { slug: string; id: number | string }, { rejectValue: SerializableApiError }>("warehouse/resume", async ({ slug, id }, { rejectWithValue }) => { try { return await warehouseService.resume(slug, id); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const archiveWarehouse = createAsyncThunk<Warehouse, { slug: string; id: number | string; reason?: string }, { rejectValue: SerializableApiError }>("warehouse/archive", async ({ slug, id, reason }, { rejectWithValue }) => { try { return await warehouseService.archive(slug, id, reason); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const restoreWarehouse = createAsyncThunk<Warehouse, { slug: string; id: number | string }, { rejectValue: SerializableApiError }>("warehouse/restore", async ({ slug, id }, { rejectWithValue }) => { try { return await warehouseService.restore(slug, id); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const setDefaultWarehouse = createAsyncThunk<Warehouse, { slug: string; id: number | string }, { rejectValue: SerializableApiError }>("warehouse/setDefault", async ({ slug, id }, { rejectWithValue }) => { try { return await warehouseService.setDefault(slug, id); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const unsetDefaultWarehouse = createAsyncThunk<Warehouse, { slug: string; id: number | string }, { rejectValue: SerializableApiError }>("warehouse/unsetDefault", async ({ slug, id }, { rejectWithValue }) => { try { return await warehouseService.unsetDefault(slug, id); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });

const initialState = { warehouses: { items: [], pagination: {}, loading: false, submitting: false, error: null, lastUpdated: null }, warehouse: { entity: null, loading: false, submitting: false, error: null, lastUpdated: null } } as any;

const warehouseSlice = createSlice({
    name: "warehouse",
    initialState,
    reducers: { clearWarehouseError: (state) => { state.warehouses.error = null; state.warehouse.error = null; }, resetWarehouseEntity: (state) => { state.warehouse = initialState.warehouse; } },
    extraReducers: (builder) => {
        const handlePendingList = (state: any) => { state.warehouses.loading = true; state.warehouses.error = null; };
        const handleRejectedList = (state: any, action: any) => { state.warehouses.loading = false; state.warehouses.error = action.payload; };
        const handlePendingEntity = (state: any) => { state.warehouse.loading = true; state.warehouse.error = null; };
        const handleSubmittingEntity = (state: any) => { state.warehouse.submitting = true; state.warehouse.error = null; };
        const handleRejectedEntity = (state: any, action: any) => { state.warehouse.loading = false; state.warehouse.submitting = false; state.warehouse.error = action.payload; };
        const handleFulfilledEntity = (state: any, action: any) => { state.warehouse.loading = false; state.warehouse.submitting = false; state.warehouse.entity = action.payload; state.warehouse.lastUpdated = Date.now(); };

        builder.addCase(fetchWarehouses.pending, handlePendingList).addCase(fetchWarehouses.fulfilled, (state: any, action: any) => { state.warehouses.loading = false; state.warehouses.items = action.payload.items; state.warehouses.pagination = action.payload.pagination; state.warehouses.lastUpdated = Date.now(); }).addCase(fetchWarehouses.rejected, handleRejectedList);
        builder.addCase(fetchWarehouse.pending, handlePendingEntity).addCase(fetchWarehouse.fulfilled, handleFulfilledEntity).addCase(fetchWarehouse.rejected, handleRejectedEntity);
        builder.addCase(createWarehouse.pending, handleSubmittingEntity).addCase(createWarehouse.fulfilled, (state: any, action: any) => { state.warehouse.submitting = false; state.warehouses.items.unshift(action.payload); }).addCase(createWarehouse.rejected, handleRejectedEntity);
        builder.addCase(updateWarehouse.pending, handleSubmittingEntity).addCase(updateWarehouse.fulfilled, (state: any, action: any) => { state.warehouse.submitting = false; state.warehouse.entity = action.payload; const idx = state.warehouses.items.findIndex((w: any) => w.id === action.payload.id); if (idx !== -1) state.warehouses.items[idx] = action.payload; }).addCase(updateWarehouse.rejected, handleRejectedEntity);
        builder.addCase(deleteWarehouse.pending, handleSubmittingEntity).addCase(deleteWarehouse.fulfilled, (state: any, action: any) => { state.warehouse.submitting = false; const id = action.meta.arg.id; state.warehouses.items = state.warehouses.items.filter((w: any) => w.id !== id); if (state.warehouse.entity?.id === id) state.warehouse.entity = null; }).addCase(deleteWarehouse.rejected, handleRejectedEntity);

        [activateWarehouse, deactivateWarehouse, suspendWarehouse, resumeWarehouse, archiveWarehouse, restoreWarehouse, setDefaultWarehouse, unsetDefaultWarehouse].forEach((thunk: any) => {
            builder.addCase(thunk.pending, handleSubmittingEntity).addCase(thunk.fulfilled, (state: any, action: any) => { state.warehouse.submitting = false; state.warehouse.entity = action.payload; const idx = state.warehouses.items.findIndex((w: any) => w.id === action.payload.id); if (idx !== -1) state.warehouses.items[idx] = action.payload; }).addCase(thunk.rejected, handleRejectedEntity);
        });
    },
});

export const { clearWarehouseError, resetWarehouseEntity } = warehouseSlice.actions;
export const warehouseReducer = warehouseSlice.reducer;