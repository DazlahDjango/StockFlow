import { combineReducers } from "@reduxjs/toolkit";
import { tenantReducer, membershipReducer, invitationReducer, domainReducer, settingsReducer, contextReducer } from "./slices";
import { tenantListenerMiddleware, slugChanged, sessionExpired, setUnauthorizedDispatcher, UNAUTHORIZED_EVENT } from "./middleware";
import type { TenantState } from "./slices/tenant.slice";
import type { MembershipState } from "./slices/membership.slice";
import type { InvitationState } from "./slices/invitation.slice";
import type { DomainState } from "./slices/domain.slice";
import type { SettingsState } from "./slices/settings.slice";
import type { ContextState } from "./slices/context.slice";

export const tenantsReducers = combineReducers({
    tenant: tenantReducer,
    membership: membershipReducer,
    invitation: invitationReducer,
    domain: domainReducer,
    settings: settingsReducer,
    context: contextReducer,
});

export type TenantsState = {
    tenant: TenantState;
    membership: MembershipState;
    invitation: InvitationState;
    domain: DomainState;
    settings: SettingsState;
    context: ContextState;
};

export { tenantListenerMiddleware, slugChanged, sessionExpired, setUnauthorizedDispatcher, UNAUTHORIZED_EVENT };

export * from "./slices";
export * from "./selectors";