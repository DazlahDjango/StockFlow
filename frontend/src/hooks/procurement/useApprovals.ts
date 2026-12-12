import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    clearApprovalError,
    decideApprovalThunk,
    fetchApprovalDetailThunk,
    fetchApprovalsThunk,
    resetApprovalDetail,
    resetApprovalState,
} from "@/store/procurement";
import {
    selectApprovalDetail,
    selectApprovalDetailError,
    selectApprovalDetailLoading,
    selectApprovalListCount,
    selectApprovalListError,
    selectApprovalListHasNext,
    selectApprovalListHasPrevious,
    selectApprovalListIsEmpty,
    selectApprovalListLoading,
    selectApprovalListMeta,
    selectApprovalListPage,
    selectApprovalListPageSize,
    selectApprovalListTotalPages,
    selectApprovalMutationError,
    selectApprovalMutationLastCompletedAt,
    selectApprovalMutationLoading,
    selectApprovalQueueSummary,
    selectApprovals,
} from "@/store/procurement";
import type { ApprovalDecisionInput, ApprovalFilters } from "@/types/procurement";

export const useApprovals = () => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectApprovals);
    const loading = useAppSelector(selectApprovalListLoading);
    const error = useAppSelector(selectApprovalListError);
    const count = useAppSelector(selectApprovalListCount);
    const page = useAppSelector(selectApprovalListPage);
    const pageSize = useAppSelector(selectApprovalListPageSize);
    const totalPages = useAppSelector(selectApprovalListTotalPages);
    const hasNext = useAppSelector(selectApprovalListHasNext);
    const hasPrevious = useAppSelector(selectApprovalListHasPrevious);
    const isEmpty = useAppSelector(selectApprovalListIsEmpty);
    const meta = useAppSelector(selectApprovalListMeta);
    const summary = useAppSelector(selectApprovalQueueSummary);
    const mutationLoading = useAppSelector(selectApprovalMutationLoading);
    const mutationError = useAppSelector(selectApprovalMutationError);
    const lastCompletedAt = useAppSelector(selectApprovalMutationLastCompletedAt);

    const fetchList = useCallback((tenantSlug: string, filters?: ApprovalFilters) => dispatch(fetchApprovalsThunk({ tenantSlug, filters })).unwrap(), [dispatch]);
    const fetchDetail = useCallback((tenantSlug: string, approvalId: number | string) => dispatch(fetchApprovalDetailThunk({ tenantSlug, approvalId })).unwrap(), [dispatch]);
    const decide = useCallback((tenantSlug: string, approvalId: number | string, payload: ApprovalDecisionInput) => dispatch(decideApprovalThunk({ tenantSlug, approvalId, payload })).unwrap(), [dispatch]);
    const resetList = useCallback(() => dispatch(resetApprovalState()), [dispatch]);
    const resetDetail = useCallback(() => dispatch(resetApprovalDetail()), [dispatch]);
    const clearError = useCallback(() => dispatch(clearApprovalError()), [dispatch]);

    return useMemo(() => ({ items, loading, error, count, page, pageSize, totalPages, hasNext, hasPrevious, isEmpty, meta, summary, mutationLoading, mutationError, lastCompletedAt, fetchList, fetchDetail, decide, resetList, resetDetail, clearError }), [items, loading, error, count, page, pageSize, totalPages, hasNext, hasPrevious, isEmpty, meta, summary, mutationLoading, mutationError, lastCompletedAt, fetchList, fetchDetail, decide, resetList, resetDetail, clearError]);
};

export const useApprovalDetail = () => {
    const dispatch = useAppDispatch();
    const item = useAppSelector(selectApprovalDetail);
    const loading = useAppSelector(selectApprovalDetailLoading);
    const error = useAppSelector(selectApprovalDetailError);
    const mutationLoading = useAppSelector(selectApprovalMutationLoading);
    const mutationError = useAppSelector(selectApprovalMutationError);

    const fetchDetail = useCallback((tenantSlug: string, approvalId: number | string) => dispatch(fetchApprovalDetailThunk({ tenantSlug, approvalId })).unwrap(), [dispatch]);
    const decide = useCallback((tenantSlug: string, approvalId: number | string, payload: ApprovalDecisionInput) => dispatch(decideApprovalThunk({ tenantSlug, approvalId, payload })).unwrap(), [dispatch]);
    const reset = useCallback(() => dispatch(resetApprovalDetail()), [dispatch]);

    return useMemo(() => ({ item, loading, error, mutationLoading, mutationError, fetchDetail, decide, reset }), [item, loading, error, mutationLoading, mutationError, fetchDetail, decide, reset]);
};