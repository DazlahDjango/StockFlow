import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchAdjustments, fetchAdjustmentDetail, createAdjustment, approveAdjustment, rejectAdjustment, postAdjustment, clearAdjustmentError } from "@/store/inventory";
import { selectAdjustments, selectAdjustmentListLoading, selectAdjustmentListError, selectAdjustmentListMeta, selectAdjustmentDetail, selectAdjustmentDetailLoading, selectAdjustmentDetailError, selectAdjustmentMutationLoading, selectAdjustmentMutationError, selectDraftAdjustments, selectPendingApprovalAdjustments, selectApprovedAdjustments, selectPostedAdjustments, selectRejectedAdjustments, selectCancelledAdjustments, selectAdjustmentLineCount, selectAdjustmentTotalQuantity } from "@/store/inventory";
import type { CreateAdjustmentPayload } from "@/types/inventory";

export const useAdjustments = (tenantSlug: string, filters?: Record<string, unknown>) => {
    const dispatch = useAppDispatch();
    const adjustments = useAppSelector(selectAdjustments);
    const loading = useAppSelector(selectAdjustmentListLoading);
    const error = useAppSelector(selectAdjustmentListError);
    const meta = useAppSelector(selectAdjustmentListMeta);
    const draft = useAppSelector(selectDraftAdjustments);
    const pendingApproval = useAppSelector(selectPendingApprovalAdjustments);
    const approved = useAppSelector(selectApprovedAdjustments);
    const posted = useAppSelector(selectPostedAdjustments);
    const rejected = useAppSelector(selectRejectedAdjustments);
    const cancelled = useAppSelector(selectCancelledAdjustments);
    const mutationLoading = useAppSelector(selectAdjustmentMutationLoading);
    const mutationError = useAppSelector(selectAdjustmentMutationError);

    const load = useCallback(() => {
        if (tenantSlug) {
            dispatch(fetchAdjustments({ tenantSlug, filters }));
        }
    }, [dispatch, tenantSlug, filters]);

    useEffect(() => {
        load();
    }, [load]);

    const create = useCallback(async (payload: CreateAdjustmentPayload) => {
        return await dispatch(createAdjustment({ tenantSlug, payload })).unwrap();
    }, [dispatch, tenantSlug]);

    const approve = useCallback(async (id: string) => {
        return await dispatch(approveAdjustment({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const reject = useCallback(async (id: string) => {
        return await dispatch(rejectAdjustment({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const post = useCallback(async (id: string, idempotencyKey: string) => {
        return await dispatch(postAdjustment({ tenantSlug, id, idempotencyKey })).unwrap();
    }, [dispatch, tenantSlug]);

    const clearError = useCallback(() => {
        dispatch(clearAdjustmentError());
    }, [dispatch]);

    return { adjustments, draft, pendingApproval, approved, posted, rejected, cancelled, loading, error, meta, mutationLoading, mutationError, load, create, approve, reject, post, clearError };
};

export const useAdjustmentDetail = (tenantSlug: string, id?: string) => {
    const dispatch = useAppDispatch();
    const adjustment = useAppSelector(selectAdjustmentDetail);
    const loading = useAppSelector(selectAdjustmentDetailLoading);
    const error = useAppSelector(selectAdjustmentDetailError);
    const lineCount = useAppSelector(selectAdjustmentLineCount);
    const totalQuantity = useAppSelector(selectAdjustmentTotalQuantity);

    useEffect(() => {
        if (tenantSlug && id) {
            dispatch(fetchAdjustmentDetail({ tenantSlug, id }));
        }
    }, [dispatch, tenantSlug, id]);

    return { adjustment, loading, error, lineCount, totalQuantity };
};