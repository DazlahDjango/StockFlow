import { createAction, createListenerMiddleware } from "@reduxjs/toolkit";
import type { TypedStartListening } from "@reduxjs/toolkit";
import type { AppDispatch, RootState } from "../../store";
import { clearContext, fetchTenantContext } from "../slices/context.slice";
import { clearCurrentTenant, clearTenantError } from "../slices/tenant.slice";
import { clearCurrentMember, clearMembershipError } from "../slices/membership.slice";
import { clearInvitationError, clearInvitations } from "../slices/invitation.slice";
import { clearDomainError, clearDomains } from "../slices/domain.slice";
import { clearSettings, clearSettingsError, fetchSettings } from "../slices/settings.slice";

export const slugChanged = createAction<string>("tenants/context/slugChanged");
export const sessionExpired = createAction("tenants/session/expired");

export const UNAUTHORIZED_EVENT = "auth:unauthorized";

export const tenantListenerMiddleware = createListenerMiddleware<RootState, AppDispatch>();

const startAppListening = tenantListenerMiddleware.startListening as TypedStartListening<RootState, AppDispatch>;

const clearTenantBundle = (dispatch: AppDispatch): void => {
    dispatch(clearContext());
    dispatch(clearCurrentTenant());
    dispatch(clearCurrentMember());
    dispatch(clearInvitations());
    dispatch(clearDomains());
    dispatch(clearSettings());
    dispatch(clearTenantError());
    dispatch(clearMembershipError());
    dispatch(clearInvitationError());
    dispatch(clearDomainError());
    dispatch(clearSettingsError());
};

let currentSlug: string | null = null;
let unauthorizedDispatcher: ((action: ReturnType<typeof sessionExpired>) => void) | null = null;

export const setUnauthorizedDispatcher = (fn: (action: ReturnType<typeof sessionExpired>) => void): void => {
    unauthorizedDispatcher = fn;
};

startAppListening({
    actionCreator: slugChanged,
    effect: async (action, listenerApi) => {
        const nextSlug = action.payload;
        if (nextSlug === currentSlug) return;
        currentSlug = nextSlug;
        clearTenantBundle(listenerApi.dispatch);
        listenerApi.dispatch(fetchTenantContext(nextSlug));
        listenerApi.dispatch(fetchSettings(nextSlug));
    },
});

startAppListening({
    actionCreator: sessionExpired,
    effect: async (_action, listenerApi) => {
        currentSlug = null;
        clearTenantBundle(listenerApi.dispatch);
    },
});

startAppListening({
    type: "auth/logout",
    effect: async (_action, listenerApi) => {
        listenerApi.dispatch(sessionExpired());
    },
});

if (typeof window !== "undefined") {
    window.addEventListener(UNAUTHORIZED_EVENT, () => {
        if (unauthorizedDispatcher) unauthorizedDispatcher(sessionExpired());
    });
}