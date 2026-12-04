import type { RootState } from "@/store";
import { selectItems, selectPagination, selectTotalCount, selectLoading, selectSubmitting, selectError } from "./base.selectors";
import type { Warehouse } from "@/types/warehouse";

const selectWarehouseState = (state: RootState) => state.warehouse.warehouses;
const selectWarehouseEntityState = (state: RootState) => state.warehouse.warehouses.warehouse;

export const selectWarehouseList = (state: RootState) => selectItems(selectWarehouseState(state).warehouses);
export const selectWarehousePagination = (state: RootState) => selectPagination(selectWarehouseState(state).warehouses);
export const selectWarehouseTotalCount = (state: RootState) => selectTotalCount(selectWarehouseState(state).warehouses);
export const selectWarehouseListLoading = (state: RootState) => selectLoading(selectWarehouseState(state).warehouses);
export const selectWarehouseListError = (state: RootState) => selectError(selectWarehouseState(state).warehouses);

export const selectWarehouseEntity = (state: RootState) => selectWarehouseEntityState(state).entity;
export const selectWarehouseEntityLoading = (state: RootState) => selectLoading(selectWarehouseEntityState(state));
export const selectWarehouseSubmitting = (state: RootState) => selectSubmitting(selectWarehouseEntityState(state));
export const selectWarehouseEntityError = (state: RootState) => selectError(selectWarehouseEntityState(state));

export const selectDefaultWarehouse = (state: RootState) => (selectItems(selectWarehouseState(state).warehouses) as Warehouse[]).find(w => w.is_default) || null;