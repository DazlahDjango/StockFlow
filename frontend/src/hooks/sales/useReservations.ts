// frontend/src/hooks/sales/useReservations.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchReservations,
    fetchReservation,
    createReservation,
    releaseReservation,
    reserveOrder,
    fetchExpiringReservations,
    selectReservations,
    selectReservationsLoading,
    selectReservationById,
    selectReservationDetail,
    selectReservationsExpiring,
    selectActiveReservations,
} from "@/store/sales";
import type {
    Reservation,
    ReservationCreatePayload,
    ReservationFilters,
    ReservationListItem,
    ReservationReleasePayload,
    ReservationReserveOrderPayload,
} from "@/types/sales";

export interface UseReservationsResult {
    items: ReservationListItem[];
    loading: boolean;
    active: ReservationListItem[];
    expiring: ReservationListItem[];
    detail: Reservation | null;
    fetchAll: (filters?: ReservationFilters) => Promise<void>;
    fetchOne: (reservationId: string) => Promise<Reservation>;
    create: (payload: ReservationCreatePayload) => Promise<Reservation>;
    release: (reservationId: string, payload?: ReservationReleasePayload) => Promise<Reservation>;
    reserveOrder: (payload: ReservationReserveOrderPayload) => Promise<ReservationListItem[]>;
    loadExpiring: () => Promise<void>;
    getById: (reservationId: string) => ReservationListItem | null;
}

export const useReservations = (tenantSlug: string): UseReservationsResult => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectReservations);
    const loading = useAppSelector(selectReservationsLoading);
    const active = useAppSelector(selectActiveReservations);
    const expiring = useAppSelector(selectReservationsExpiring);
    const detail = useAppSelector(selectReservationDetail);

    const fetchAll = useCallback(async (filters?: ReservationFilters) => { await dispatch(fetchReservations({ tenantSlug, filters })).unwrap(); }, [dispatch, tenantSlug]);
    const fetchOne = useCallback(async (reservationId: string) => dispatch(fetchReservation({ tenantSlug, reservationId })).unwrap(), [dispatch, tenantSlug]);
    const create = useCallback(async (payload: ReservationCreatePayload) => dispatch(createReservation({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const release = useCallback(async (reservationId: string, payload?: ReservationReleasePayload) => dispatch(releaseReservation({ tenantSlug, reservationId, payload })).unwrap(), [dispatch, tenantSlug]);
    const reserveOrderHook = useCallback(async (payload: ReservationReserveOrderPayload) => dispatch(reserveOrder({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const loadExpiring = useCallback(async () => { await dispatch(fetchExpiringReservations({ tenantSlug })).unwrap(); }, [dispatch, tenantSlug]);
    const getById = useCallback((reservationId: string) => selectReservationById({ sales: { reservations: { reservations: { items, byId: {}, meta: { page: 1, pageSize: 25, totalCount: 0, totalPages: 1 }, filters: {}, loading: false, error: null, lastUpdated: null } } } } as never, reservationId), [items]);

    return useMemo(() => ({ items, loading, active, expiring, detail, fetchAll, fetchOne, create, release, reserveOrder: reserveOrderHook, loadExpiring, getById }), [items, loading, active, expiring, detail, fetchAll, fetchOne, create, release, reserveOrderHook, loadExpiring, getById]);
};