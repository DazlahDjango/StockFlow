import type { RootState } from "@/store";
import { selectItems, selectPagination, selectLoading, selectSubmitting, selectError } from "./base.selectors";

const selectCapacityState = (state: RootState) => state.warehouse.capacities;

export const selectCapacityList = (state: RootState, warehouseId: number | string) => selectItems(selectCapacityState(state).capacities[warehouseId] || { items: [], pagination: {}, loading: false, submitting: false, error: null, lastUpdated: null });
export const selectCapacityPagination = (state: RootState, warehouseId: number | string) => selectPagination(selectCapacityState(state).capacities[warehouseId] || { items: [], pagination: {}, loading: false, submitting: false, error: null, lastUpdated: null });
export const selectCapacityListLoading = (state: RootState, warehouseId: number | string) => selectLoading(selectCapacityState(state).capacities[warehouseId] || { loading: false, submitting: false, error: null, lastUpdated: null } as any);
export const selectCapacityListError = (state: RootState, warehouseId: number | string) => selectError(selectCapacityState(state).capacities[warehouseId] || { loading: false, submitting: false, error: null, lastUpdated: null } as any);

export const selectCapacityEntity = (state: RootState, warehouseId: number | string, capacityId: number | string) => {
    const mapKey = `${warehouseId}-${capacityId}`;
    return selectCapacityState(state).capacity[mapKey]?.entity || null;
};

export const selectCapacitySubmitting = (state: RootState, warehouseId: number | string, capacityId?: number | string) => {
    const mapKey = capacityId ? `${warehouseId}-${capacityId}` : null;
    if (mapKey && selectCapacityState(state).capacity[mapKey]) {
        return selectSubmitting(selectCapacityState(state).capacity[mapKey]);
    }
    return selectSubmitting(selectCapacityState(state).capacities[warehouseId] || { submitting: false } as any);
};

export const selectCapacityUtilization = (state: RootState, warehouseId: number | string) => selectCapacityState(state).capacityUtilization[warehouseId]?.data || [];
export const selectCapacityUtilizationLoading = (state: RootState, warehouseId: number | string) => selectCapacityState(state).capacityUtilization[warehouseId]?.loading ?? false;