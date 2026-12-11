// frontend/src/store/sales/selectors/reservation.selectors.ts

import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { ReservationListItem } from "@/types/sales";
import * as base from "./base.selectors";

export const selectReservationState = (state: RootState) => state.sales.reservations.reservations;
export const selectReservationDetailState = (state: RootState) => state.sales.reservations.reservationDetail;
export const selectReservationsExpiringState = (state: RootState) => state.sales.reservations.reservationsExpiring;

export const selectReservations = (state: RootState) => base.selectItems(selectReservationState(state));
export const selectReservationMeta = (state: RootState) => base.selectMeta(selectReservationState(state));
export const selectReservationsLoading = (state: RootState) => base.selectLoading(selectReservationState(state));
export const selectReservationById = (state: RootState, id: string) => base.selectById(selectReservationState(state), id);

export const selectReservationDetail = (state: RootState) => base.selectEntity(selectReservationDetailState(state));
export const selectReservationsExpiring = (state: RootState) => selectReservationsExpiringState(state).items;
export const selectReservationsExpiringLoading = (state: RootState) => base.selectLoading(selectReservationsExpiringState(state));

export const selectActiveReservations = createSelector([selectReservations], (items: ReservationListItem[]) =>
    items.filter((r) => r.status === "active" || r.status === "partially_consumed"),
);