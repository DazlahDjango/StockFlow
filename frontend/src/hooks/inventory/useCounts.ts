import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchCounts, fetchCountDetail, createCount, submitCount, reviewCount, postCount, cancelCount, fetchCountVariance, clearCountError } from "@/store/inventory";
import { selectCounts, selectCountListLoading, selectCountListError, selectCountListMeta, selectCountDetail, selectCountDetailLoading, selectCountDetailError, selectCountVarianceReport, selectCountVarianceLoading, selectCountVarianceError, selectCountMutationLoading, selectCountMutationError, selectOpenCounts, selectSubmittedCounts, selectReviewedCounts, selectPostedCounts, selectCancelledCounts, selectCountLineCount, selectCountLinesWithVariance } from "@/store/inventory";
import type { CreateCountPayload, SubmitCountPayload } from "@/types/inventory";

export const useCounts = (tenantSlug: string, filters?: Record<string, unknown>) => {
    const dispatch = useAppDispatch();
    const counts = useAppSelector(selectCounts);
    const loading = useAppSelector(selectCountListLoading);
    const error = useAppSelector(selectCountListError);
    const meta = useAppSelector(selectCountListMeta);
    const open = useAppSelector(selectOpenCounts);
    const submitted = useAppSelector(selectSubmittedCounts);
    const reviewed = useAppSelector(selectReviewedCounts);
    const posted = useAppSelector(selectPostedCounts);
    const cancelled = useAppSelector(selectCancelledCounts);
    const mutationLoading = useAppSelector(selectCountMutationLoading);
    const mutationError = useAppSelector(selectCountMutationError);

    const load = useCallback(() => {
        if (tenantSlug) {
            dispatch(fetchCounts({ tenantSlug, filters }));
        }
    }, [dispatch, tenantSlug, filters]);

    useEffect(() => {
        load();
    }, [load]);

    const create = useCallback(async (payload: CreateCountPayload) => {
        return await dispatch(createCount({ tenantSlug, payload })).unwrap();
    }, [dispatch, tenantSlug]);

    const submit = useCallback(async (id: string, payload: SubmitCountPayload) => {
        return await dispatch(submitCount({ tenantSlug, id, payload })).unwrap();
    }, [dispatch, tenantSlug]);

    const review = useCallback(async (id: string) => {
        return await dispatch(reviewCount({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const post = useCallback(async (id: string, idempotencyKey: string, payload?: { reason?: string, note?: string }) => {
        return await dispatch(postCount({ tenantSlug, id, idempotencyKey, payload })).unwrap();
    }, [dispatch, tenantSlug]);

    const cancel = useCallback(async (id: string) => {
        return await dispatch(cancelCount({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const clearError = useCallback(() => {
        dispatch(clearCountError());
    }, [dispatch]);

    return { counts, open, submitted, reviewed, posted, cancelled, loading, error, meta, mutationLoading, mutationError, load, create, submit, review, post, cancel, clearError };
};

export const useCountDetail = (tenantSlug: string, id?: string) => {
    const dispatch = useAppDispatch();
    const count = useAppSelector(selectCountDetail);
    const loading = useAppSelector(selectCountDetailLoading);
    const error = useAppSelector(selectCountDetailError);
    const lineCount = useAppSelector(selectCountLineCount);
    const linesWithVariance = useAppSelector(selectCountLinesWithVariance);

    useEffect(() => {
        if (tenantSlug && id) {
            dispatch(fetchCountDetail({ tenantSlug, id }));
        }
    }, [dispatch, tenantSlug, id]);

    return { count, loading, error, lineCount, linesWithVariance };
};

export const useCountVariance = (tenantSlug: string, id?: string) => {
    const dispatch = useAppDispatch();
    const variance = useAppSelector(selectCountVarianceReport);
    const loading = useAppSelector(selectCountVarianceLoading);
    const error = useAppSelector(selectCountVarianceError);

    useEffect(() => {
        if (tenantSlug && id) {
            dispatch(fetchCountVariance({ tenantSlug, id }));
        }
    }, [dispatch, tenantSlug, id]);

    return { variance, loading, error };
};