// frontend/src/store/sales/middleware/sales.middleware.ts

import { createListenerMiddleware, type TypedStartListening } from "@reduxjs/toolkit";
import type { AppDispatch, RootState } from "@/store/types";
import { clearActor, fetchSalesActor, setActor } from "../slices/actor.slice";
import { clearCustomerDetail, setCustomerFilters } from "../slices/customer.slice";
import { clearOrderDetail, setOrderFilters } from "../slices/order.slice";

export const salesListenerMiddleware = createListenerMiddleware<RootState, AppDispatch>();

const startSalesListening = salesListenerMiddleware.startListening as TypedStartListening<RootState, AppDispatch>;

const selectTenantSlug = (state: RootState): string | null => state.tenants.tenant.current?.slug ?? null;

startSalesListening({
    actionCreator: setActor,
    effect: async (action, listenerApi) => {
        listenerApi.cancelActiveListeners();
        const tenantSlug = selectTenantSlug(listenerApi.getState());
        if (!tenantSlug) return;
        if (!action.payload || !action.payload.tenant_id) {
            listenerApi.dispatch(clearActor());
            return;
        }
        listenerApi.dispatch(fetchSalesActor({ tenantSlug }));
    },
});

startSalesListening({
    predicate: (_action, currentState, previousState) => {
        const currentTenant = selectTenantSlug(currentState);
        const previousTenant = selectTenantSlug(previousState);
        return currentTenant !== previousTenant;
    },
    effect: async (_action, listenerApi) => {
        listenerApi.cancelActiveListeners();
        listenerApi.dispatch(clearActor());
        listenerApi.dispatch(clearCustomerDetail());
        listenerApi.dispatch(clearOrderDetail());
        listenerApi.dispatch(setCustomerFilters({}));
        listenerApi.dispatch(setOrderFilters({}));
    },
});