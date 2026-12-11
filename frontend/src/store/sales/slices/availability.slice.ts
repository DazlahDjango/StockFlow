// frontend/src/store/sales/availability.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { availabilityService } from "@/services/sales";
import type {
    AvailabilityBulkRequest,
    AvailabilityBulkResponse,
    AvailabilityCheckRequest,
    AvailabilityCheckResponse,
    AvailabilitySnapshot,
    InventorySnapshot,
    WarehouseAvailability,
} from "@/types/sales";
import type { SalesDetailState } from "../types";
import { applyDetail, applyError, applyLoading, emptyDetailState } from "./shared";

export const fetchAvailabilitySnapshot = createAsyncThunk<AvailabilitySnapshot, { tenantSlug: string; productId: string; warehouseId?: string }>(
    "sales/availability/fetchProduct",
    async ({ tenantSlug, productId, warehouseId }) => availabilityService.product(tenantSlug, productId, warehouseId),
);

export const fetchWarehouseAvailability = createAsyncThunk<WarehouseAvailability, { tenantSlug: string; warehouseId: string }>(
    "sales/availability/fetchWarehouse",
    async ({ tenantSlug, warehouseId }) => availabilityService.warehouse(tenantSlug, warehouseId),
);

export const fetchBulkAvailability = createAsyncThunk<AvailabilityBulkResponse, { tenantSlug: string; payload: AvailabilityBulkRequest }>(
    "sales/availability/bulk",
    async ({ tenantSlug, payload }) => availabilityService.bulk(tenantSlug, payload),
);

export const checkAvailability = createAsyncThunk<AvailabilityCheckResponse, { tenantSlug: string; payload: AvailabilityCheckRequest }>(
    "sales/availability/check",
    async ({ tenantSlug, payload }) => availabilityService.check(tenantSlug, payload),
);

export const fetchInventorySnapshot = createAsyncThunk<InventorySnapshot, { tenantSlug: string; productId: string; warehouseId?: string }>(
    "sales/availability/inventorySnapshot",
    async ({ tenantSlug, productId, warehouseId }) => availabilityService.inventorySnapshot(tenantSlug, productId, warehouseId),
);

interface AvailabilitySliceState {
    availabilitySnapshot: SalesDetailState<AvailabilitySnapshot>;
    warehouseAvailability: SalesDetailState<WarehouseAvailability>;
    availabilityBulk: SalesDetailState<AvailabilityBulkResponse>;
    availabilityCheck: SalesDetailState<AvailabilityCheckResponse>;
    inventorySnapshot: SalesDetailState<InventorySnapshot>;
}

const initialState: AvailabilitySliceState = {
    availabilitySnapshot: emptyDetailState<AvailabilitySnapshot>(),
    warehouseAvailability: emptyDetailState<WarehouseAvailability>(),
    availabilityBulk: emptyDetailState<AvailabilityBulkResponse>(),
    availabilityCheck: emptyDetailState<AvailabilityCheckResponse>(),
    inventorySnapshot: emptyDetailState<InventorySnapshot>(),
};

export const availabilitySlice = createSlice({
    name: "salesAvailability",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder
            .addCase(fetchAvailabilitySnapshot.pending, (state) => applyLoading(state.availabilitySnapshot))
            .addCase(fetchAvailabilitySnapshot.fulfilled, (state, action) => applyDetail(state.availabilitySnapshot, action))
            .addCase(fetchAvailabilitySnapshot.rejected, (state, action) => applyError(state.availabilitySnapshot, action.error.message ?? "Failed to fetch availability"))

            .addCase(fetchWarehouseAvailability.pending, (state) => applyLoading(state.warehouseAvailability))
            .addCase(fetchWarehouseAvailability.fulfilled, (state, action) => applyDetail(state.warehouseAvailability, action))
            .addCase(fetchWarehouseAvailability.rejected, (state, action) => applyError(state.warehouseAvailability, action.error.message ?? "Failed to fetch warehouse availability"))

            .addCase(fetchBulkAvailability.pending, (state) => applyLoading(state.availabilityBulk))
            .addCase(fetchBulkAvailability.fulfilled, (state, action) => applyDetail(state.availabilityBulk, action))
            .addCase(fetchBulkAvailability.rejected, (state, action) => applyError(state.availabilityBulk, action.error.message ?? "Failed to fetch bulk availability"))

            .addCase(checkAvailability.pending, (state) => applyLoading(state.availabilityCheck))
            .addCase(checkAvailability.fulfilled, (state, action) => applyDetail(state.availabilityCheck, action))
            .addCase(checkAvailability.rejected, (state, action) => applyError(state.availabilityCheck, action.error.message ?? "Failed to check availability"))

            .addCase(fetchInventorySnapshot.pending, (state) => applyLoading(state.inventorySnapshot))
            .addCase(fetchInventorySnapshot.fulfilled, (state, action) => applyDetail(state.inventorySnapshot, action))
            .addCase(fetchInventorySnapshot.rejected, (state, action) => applyError(state.inventorySnapshot, action.error.message ?? "Failed to fetch inventory snapshot"));
    },
});

export default availabilitySlice.reducer;