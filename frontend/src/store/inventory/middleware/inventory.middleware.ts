import { isAnyOf, type Middleware } from "@reduxjs/toolkit";
import { fetchReasons, createReason, updateReason, activateReason, deactivateReason, deleteReason } from "../slices/reason.slice";
import { fetchMovements } from "../slices/movement.slice";
import { fetchBalances } from "../slices/balance.slice";
import { fetchReservations, createReservation, releaseReservation, expireReservation } from "../slices/reservation.slice";
import { fetchTransfers, createTransfer, approveTransfer, completeTransfer, cancelTransfer } from "../slices/transfer.slice";
import { fetchAdjustments, createAdjustment, approveAdjustment, rejectAdjustment, postAdjustment } from "../slices/adjustment.slice";
import { fetchCounts, createCount, submitCount, reviewCount, postCount, cancelCount } from "../slices/count.slice";

const reasonMutations = isAnyOf(createReason.fulfilled, updateReason.fulfilled, activateReason.fulfilled, deactivateReason.fulfilled, deleteReason.fulfilled);
const reservationMutations = isAnyOf(createReservation.fulfilled, releaseReservation.fulfilled, expireReservation.fulfilled);
const transferMutations = isAnyOf(createTransfer.fulfilled, approveTransfer.fulfilled, completeTransfer.fulfilled, cancelTransfer.fulfilled);
const adjustmentMutations = isAnyOf(createAdjustment.fulfilled, approveAdjustment.fulfilled, rejectAdjustment.fulfilled, postAdjustment.fulfilled);
const countMutations = isAnyOf(createCount.fulfilled, submitCount.fulfilled, reviewCount.fulfilled, postCount.fulfilled, cancelCount.fulfilled);

export const inventoryMiddleware: Middleware = (store) => (next) => (action) => {
    const result = next(action);

    if (reasonMutations(action)) {
        const state = store.getState();
        const slug = (action.meta.arg as { tenantSlug?: string }).tenantSlug;
        if (slug) {
            store.dispatch(fetchReasons({ tenantSlug: slug, filters: {} }) as any);
        }
    }

    if (reservationMutations(action)) {
        const state = store.getState();
        const slug = (action.meta.arg as { tenantSlug?: string }).tenantSlug;
        if (slug) {
            store.dispatch(fetchReservations({ tenantSlug: slug, filters: {} }) as any);
            store.dispatch(fetchBalances({ tenantSlug: slug, filters: {} }) as any);
        }
    }

    if (transferMutations(action)) {
        const state = store.getState();
        const slug = (action.meta.arg as { tenantSlug?: string }).tenantSlug;
        if (slug) {
            store.dispatch(fetchTransfers({ tenantSlug: slug, filters: {} }) as any);
            store.dispatch(fetchBalances({ tenantSlug: slug, filters: {} }) as any);
            store.dispatch(fetchMovements({ tenantSlug: slug, filters: {} }) as any);
        }
    }

    if (adjustmentMutations(action)) {
        const state = store.getState();
        const slug = (action.meta.arg as { tenantSlug?: string }).tenantSlug;
        if (slug) {
            store.dispatch(fetchAdjustments({ tenantSlug: slug, filters: {} }) as any);
            store.dispatch(fetchBalances({ tenantSlug: slug, filters: {} }) as any);
            store.dispatch(fetchMovements({ tenantSlug: slug, filters: {} }) as any);
        }
    }

    if (countMutations(action)) {
        const state = store.getState();
        const slug = (action.meta.arg as { tenantSlug?: string }).tenantSlug;
        if (slug) {
            store.dispatch(fetchCounts({ tenantSlug: slug, filters: {} }) as any);
            store.dispatch(fetchBalances({ tenantSlug: slug, filters: {} }) as any);
            store.dispatch(fetchMovements({ tenantSlug: slug, filters: {} }) as any);
        }
    }

    return result;
};