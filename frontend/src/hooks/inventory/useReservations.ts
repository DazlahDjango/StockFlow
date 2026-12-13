import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchReservations, fetchReservationDetail, createReservation, releaseReservation, expireReservation, clearReservationError } from "@/store/inventory";
import { selectReservations, selectReservationListLoading, selectReservationListError, selectReservationListMeta, selectReservationDetail, selectReservationDetailLoading, selectReservationDetailError, selectReservationMutationLoading, selectReservationMutationError, selectActiveReservations, selectCommittedReservations, selectReleasedReservations, selectExpiredReservations } from "@/store/inventory";
import type { CreateReservationPayload } from "@/types/inventory";

export const useReservations = (tenantSlug: string, filters?: Record<string, unknown>) => {
    const dispatch = useAppDispatch();
    const reservations = useAppSelector(selectReservations);
    const loading = useAppSelector(selectReservationListLoading);
    const error = useAppSelector(selectReservationListError);
    const meta = useAppSelector(selectReservationListMeta);
    const active = useAppSelector(selectActiveReservations);
    const committed = useAppSelector(selectCommittedReservations);
    const released = useAppSelector(selectReleasedReservations);
    const expired = useAppSelector(selectExpiredReservations);
    const mutationLoading = useAppSelector(selectReservationMutationLoading);
    const mutationError = useAppSelector(selectReservationMutationError);

    const load = useCallback(() => {
        if (tenantSlug) {
            dispatch(fetchReservations({ tenantSlug, filters }));
        }
    }, [dispatch, tenantSlug, filters]);

    useEffect(() => {
        load();
    }, [load]);

    const create = useCallback(async (payload: CreateReservationPayload) => {
        return await dispatch(createReservation({ tenantSlug, payload })).unwrap();
    }, [dispatch, tenantSlug]);

    const release = useCallback(async (id: string) => {
        return await dispatch(releaseReservation({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const expire = useCallback(async (id: string) => {
        return await dispatch(expireReservation({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const clearError = useCallback(() => {
        dispatch(clearReservationError());
    }, [dispatch]);

    return { reservations, active, committed, released, expired, loading, error, meta, mutationLoading, mutationError, load, create, release, expire, clearError };
};

export const useReservationDetail = (tenantSlug: string, id?: string) => {
    const dispatch = useAppDispatch();
    const reservation = useAppSelector(selectReservationDetail);
    const loading = useAppSelector(selectReservationDetailLoading);
    const error = useAppSelector(selectReservationDetailError);

    useEffect(() => {
        if (tenantSlug && id) {
            dispatch(fetchReservationDetail({ tenantSlug, id }));
        }
    }, [dispatch, tenantSlug, id]);

    return { reservation, loading, error };
};