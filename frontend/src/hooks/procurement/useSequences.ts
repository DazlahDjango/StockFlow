import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    clearSequenceError,
    createSequenceThunk,
    deleteSequenceThunk,
    fetchSequenceDetailThunk,
    fetchSequencesThunk,
    resetSequenceDetail,
    resetSequenceState,
    resetSequenceThunk,
    updateSequenceThunk,
} from "@/store/procurement";
import {
    selectSequenceDetail,
    selectSequenceDetailError,
    selectSequenceDetailLoading,
    selectSequenceListCount,
    selectSequenceListError,
    selectSequenceListHasNext,
    selectSequenceListHasPrevious,
    selectSequenceListIsEmpty,
    selectSequenceListLoading,
    selectSequenceListMeta,
    selectSequenceListPage,
    selectSequenceListPageSize,
    selectSequenceListTotalPages,
    selectSequenceMutationError,
    selectSequenceMutationLastCompletedAt,
    selectSequenceMutationLoading,
    selectSequencePreview,
    selectSequences,
} from "@/store/procurement";
import type { SequenceFilters, SequenceInput, SequenceUpdateInput } from "@/types/procurement";

export const useSequences = () => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectSequences);
    const loading = useAppSelector(selectSequenceListLoading);
    const error = useAppSelector(selectSequenceListError);
    const count = useAppSelector(selectSequenceListCount);
    const page = useAppSelector(selectSequenceListPage);
    const pageSize = useAppSelector(selectSequenceListPageSize);
    const totalPages = useAppSelector(selectSequenceListTotalPages);
    const hasNext = useAppSelector(selectSequenceListHasNext);
    const hasPrevious = useAppSelector(selectSequenceListHasPrevious);
    const isEmpty = useAppSelector(selectSequenceListIsEmpty);
    const meta = useAppSelector(selectSequenceListMeta);
    const mutationLoading = useAppSelector(selectSequenceMutationLoading);
    const mutationError = useAppSelector(selectSequenceMutationError);
    const lastCompletedAt = useAppSelector(selectSequenceMutationLastCompletedAt);

    const fetchList = useCallback((tenantSlug: string, filters?: SequenceFilters) => dispatch(fetchSequencesThunk({ tenantSlug, filters })).unwrap(), [dispatch]);
    const fetchDetail = useCallback((tenantSlug: string, sequenceId: number | string) => dispatch(fetchSequenceDetailThunk({ tenantSlug, sequenceId })).unwrap(), [dispatch]);
    const create = useCallback((tenantSlug: string, payload: SequenceInput) => dispatch(createSequenceThunk({ tenantSlug, payload })).unwrap(), [dispatch]);
    const update = useCallback((tenantSlug: string, sequenceId: number | string, payload: SequenceUpdateInput) => dispatch(updateSequenceThunk({ tenantSlug, sequenceId, payload })).unwrap(), [dispatch]);
    const remove = useCallback((tenantSlug: string, sequenceId: number | string) => dispatch(deleteSequenceThunk({ tenantSlug, sequenceId })).unwrap(), [dispatch]);
    const reset = useCallback((tenantSlug: string, sequenceId: number | string) => dispatch(resetSequenceThunk({ tenantSlug, sequenceId })).unwrap(), [dispatch]);
    const resetList = useCallback(() => dispatch(resetSequenceState()), [dispatch]);
    const resetDetail = useCallback(() => dispatch(resetSequenceDetail()), [dispatch]);
    const clearError = useCallback(() => dispatch(clearSequenceError()), [dispatch]);

    return useMemo(() => ({ items, loading, error, count, page, pageSize, totalPages, hasNext, hasPrevious, isEmpty, meta, mutationLoading, mutationError, lastCompletedAt, fetchList, fetchDetail, create, update, remove, reset, resetList, resetDetail, clearError }), [items, loading, error, count, page, pageSize, totalPages, hasNext, hasPrevious, isEmpty, meta, mutationLoading, mutationError, lastCompletedAt, fetchList, fetchDetail, create, update, remove, reset, resetList, resetDetail, clearError]);
};

export const useSequenceDetail = () => {
    const dispatch = useAppDispatch();
    const item = useAppSelector(selectSequenceDetail);
    const loading = useAppSelector(selectSequenceDetailLoading);
    const error = useAppSelector(selectSequenceDetailError);
    const preview = useAppSelector(selectSequencePreview);
    const mutationLoading = useAppSelector(selectSequenceMutationLoading);
    const mutationError = useAppSelector(selectSequenceMutationError);

    const fetchDetail = useCallback((tenantSlug: string, sequenceId: number | string) => dispatch(fetchSequenceDetailThunk({ tenantSlug, sequenceId })).unwrap(), [dispatch]);
    const update = useCallback((tenantSlug: string, sequenceId: number | string, payload: SequenceUpdateInput) => dispatch(updateSequenceThunk({ tenantSlug, sequenceId, payload })).unwrap(), [dispatch]);
    const reset = useCallback((tenantSlug: string, sequenceId: number | string) => dispatch(resetSequenceThunk({ tenantSlug, sequenceId })).unwrap(), [dispatch]);
    const resetDetail = useCallback(() => dispatch(resetSequenceDetail()), [dispatch]);

    return useMemo(() => ({ item, loading, error, preview, mutationLoading, mutationError, fetchDetail, update, reset, resetDetail }), [item, loading, error, preview, mutationLoading, mutationError, fetchDetail, update, reset, resetDetail]);
};