import type { RootState } from "@/store";
import { selectItems, selectPagination, selectLoading, selectSubmitting, selectError } from "./base.selectors";

const selectLocationState = (state: RootState) => state.warehouse.locations;

export const selectLocationList = (state: RootState, warehouseId: number | string) => selectItems(selectLocationState(state).locations[warehouseId] || { items: [], pagination: {}, loading: false, submitting: false, error: null, lastUpdated: null });
export const selectLocationPagination = (state: RootState, warehouseId: number | string) => selectPagination(selectLocationState(state).locations[warehouseId] || { items: [], pagination: {}, loading: false, submitting: false, error: null, lastUpdated: null });
export const selectLocationListLoading = (state: RootState, warehouseId: number | string) => selectLoading(selectLocationState(state).locations[warehouseId] || { loading: false, submitting: false, error: null, lastUpdated: null } as any);
export const selectLocationListError = (state: RootState, warehouseId: number | string) => selectError(selectLocationState(state).locations[warehouseId] || { loading: false, submitting: false, error: null, lastUpdated: null } as any);

export const selectLocationEntity = (state: RootState, warehouseId: number | string, locationId: number | string) => {
    const mapKey = `${warehouseId}-${locationId}`;
    return selectLocationState(state).location[mapKey]?.entity || null;
};

export const selectLocationEntityLoading = (state: RootState, warehouseId: number | string, locationId: number | string) => {
    const mapKey = `${warehouseId}-${locationId}`;
    return selectLocationState(state).location[mapKey]?.loading ?? false;
};

export const selectLocationSubmitting = (state: RootState, warehouseId: number | string, locationId?: number | string) => {
    const mapKey = locationId ? `${warehouseId}-${locationId}` : null;
    if (mapKey && selectLocationState(state).location[mapKey]) {
        return selectSubmitting(selectLocationState(state).location[mapKey]);
    }
    return selectSubmitting(selectLocationState(state).locations[warehouseId] || { submitting: false } as any);
};

export const selectLocationTreeData = (state: RootState, warehouseId: number | string) => selectLocationState(state).locationTree[warehouseId]?.data || [];
export const selectLocationTreeLoading = (state: RootState, warehouseId: number | string) => selectLocationState(state).locationTree[warehouseId]?.loading ?? false;
export const selectLocationDefaults = (state: RootState, warehouseId: number | string) => selectLocationState(state).locationDefaults[warehouseId]?.data || null;
export const selectLocationDefaultsLoading = (state: RootState, warehouseId: number | string) => selectLocationState(state).locationDefaults[warehouseId]?.loading ?? false;