// frontend/src/store/sales/selectors/availability.selectors.ts

import type { RootState } from "@/store/types";
import * as base from "./base.selectors";

export const selectAvailabilitySnapshotState = (state: RootState) => state.sales.availability.availabilitySnapshot;
export const selectWarehouseAvailabilityState = (state: RootState) => state.sales.availability.warehouseAvailability;
export const selectAvailabilityBulkState = (state: RootState) => state.sales.availability.availabilityBulk;
export const selectAvailabilityCheckState = (state: RootState) => state.sales.availability.availabilityCheck;
export const selectInventorySnapshotState = (state: RootState) => state.sales.availability.inventorySnapshot;

export const selectAvailabilitySnapshot = (state: RootState) => base.selectEntity(selectAvailabilitySnapshotState(state));
export const selectAvailabilitySnapshotLoading = (state: RootState) => base.selectLoading(selectAvailabilitySnapshotState(state));

export const selectWarehouseAvailability = (state: RootState) => base.selectEntity(selectWarehouseAvailabilityState(state));
export const selectWarehouseAvailabilityLoading = (state: RootState) => base.selectLoading(selectWarehouseAvailabilityState(state));

export const selectAvailabilityBulk = (state: RootState) => base.selectEntity(selectAvailabilityBulkState(state));
export const selectAvailabilityBulkLoading = (state: RootState) => base.selectLoading(selectAvailabilityBulkState(state));

export const selectAvailabilityCheck = (state: RootState) => base.selectEntity(selectAvailabilityCheckState(state));
export const selectAvailabilityCheckLoading = (state: RootState) => base.selectLoading(selectAvailabilityCheckState(state));

export const selectInventorySnapshot = (state: RootState) => base.selectEntity(selectInventorySnapshotState(state));
export const selectInventorySnapshotLoading = (state: RootState) => base.selectLoading(selectInventorySnapshotState(state));