import type { RootState } from "@/store";
import { selectItems, selectPagination, selectLoading, selectSubmitting, selectError } from "./base.selectors";

const selectAssignmentState = (state: RootState) => state.warehouse.assignments;

export const selectAssignmentList = (state: RootState, warehouseId: number | string) => selectItems(selectAssignmentState(state).assignments[warehouseId] || { items: [], pagination: {}, loading: false, submitting: false, error: null, lastUpdated: null });
export const selectAssignmentPagination = (state: RootState, warehouseId: number | string) => selectPagination(selectAssignmentState(state).assignments[warehouseId] || { items: [], pagination: {}, loading: false, submitting: false, error: null, lastUpdated: null });
export const selectAssignmentListLoading = (state: RootState, warehouseId: number | string) => selectLoading(selectAssignmentState(state).assignments[warehouseId] || { loading: false, submitting: false, error: null, lastUpdated: null } as any);
export const selectAssignmentListError = (state: RootState, warehouseId: number | string) => selectError(selectAssignmentState(state).assignments[warehouseId] || { loading: false, submitting: false, error: null, lastUpdated: null } as any);

export const selectAssignmentEntity = (state: RootState, warehouseId: number | string, assignmentId: number | string) => {
    const mapKey = `${warehouseId}-${assignmentId}`;
    return selectAssignmentState(state).assignment[mapKey]?.entity || null;
};

export const selectAssignmentSubmitting = (state: RootState, warehouseId: number | string, assignmentId?: number | string) => {
    const mapKey = assignmentId ? `${warehouseId}-${assignmentId}` : null;
    if (mapKey && selectAssignmentState(state).assignment[mapKey]) {
        return selectSubmitting(selectAssignmentState(state).assignment[mapKey]);
    }
    return selectSubmitting(selectAssignmentState(state).assignments[warehouseId] || { submitting: false } as any);
};