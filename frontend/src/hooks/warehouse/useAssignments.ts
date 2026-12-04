import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchAssignments, createAssignment, bulkAssign, updateAssignmentRole, setPrimaryAssignment, suspendAssignment, resumeAssignment, revokeAssignment } from "@/store/warehouse/slices/assignment.slice";
import { selectAssignmentList, selectAssignmentListLoading, selectAssignmentListError, selectAssignmentSubmitting } from "@/store/warehouse/selectors/assignment.selectors";
import type { AssignmentCreatePayload, AssignmentBulkAssignPayload, AssignmentUpdateRolePayload } from "@/types/warehouse";
import type { AssignmentListParams } from "@/services/warehouse/assignment.service";

export const useAssignments = (slug: string, warehouseId: number | string, autoFetch = true) => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(state => selectAssignmentList(state, warehouseId));
    const loading = useAppSelector(state => selectAssignmentListLoading(state, warehouseId));
    const submitting = useAppSelector(state => selectAssignmentSubmitting(state, warehouseId));
    const error = useAppSelector(state => selectAssignmentListError(state, warehouseId));

    const fetch = useCallback((params?: AssignmentListParams) => {
        return dispatch(fetchAssignments({ slug, warehouseId, params })).unwrap();
    }, [dispatch, slug, warehouseId]);

    useEffect(() => {
        if (autoFetch && slug && warehouseId) fetch();
    }, [autoFetch, slug, warehouseId, fetch]);

    const create = useCallback((payload: AssignmentCreatePayload) => dispatch(createAssignment({ slug, warehouseId, payload })).unwrap(), [dispatch, slug, warehouseId]);
    const bulkCreate = useCallback((payload: AssignmentBulkAssignPayload) => dispatch(bulkAssign({ slug, warehouseId, payload })).unwrap(), [dispatch, slug, warehouseId]);
    const updateRole = useCallback((id: number | string, payload: AssignmentUpdateRolePayload) => dispatch(updateAssignmentRole({ slug, warehouseId, id, payload })).unwrap(), [dispatch, slug, warehouseId]);
    const setPrimary = useCallback((id: number | string) => dispatch(setPrimaryAssignment({ slug, warehouseId, id })).unwrap(), [dispatch, slug, warehouseId]);
    const suspend = useCallback((id: number | string, reason?: string) => dispatch(suspendAssignment({ slug, warehouseId, id, reason })).unwrap(), [dispatch, slug, warehouseId]);
    const resume = useCallback((id: number | string) => dispatch(resumeAssignment({ slug, warehouseId, id })).unwrap(), [dispatch, slug, warehouseId]);
    const revoke = useCallback((id: number | string, reason?: string) => dispatch(revokeAssignment({ slug, warehouseId, id, reason })).unwrap(), [dispatch, slug, warehouseId]);

    return { items, loading, submitting, error, fetch, create, bulkCreate, updateRole, setPrimary, suspend, resume, revoke };
};