import { configureStore } from "@reduxjs/toolkit";
import { rootReducer } from "./rootReducer";
import {
    tenantListenerMiddleware,
    setUnauthorizedDispatcher
} from "./tenants";
import {
    authMiddleware,
    errorMiddleware,
    syncMiddleware
} from "./accounts";
import { warehouseMiddleware } from "./warehouse";

export const store = configureStore({
    reducer: rootReducer,
    devTools: import.meta.env.DEV,
    middleware: (getDefaultMiddleware) =>
        getDefaultMiddleware({
            serializableCheck: {
                ignoredActions: [
                    "accounts/auth/login/rejected",
                    "accounts/auth/verifyMfa/rejected",
                    "accounts/auth/platformLogin/rejected",
                    "accounts/auth/verifyPlatformMfa/rejected",
                    "accounts/auth/logout/rejected",
                    "accounts/auth/platformLogout/rejected",
                    "accounts/auth/restore/rejected",
                    "accounts/users/fetchList/rejected",
                    "accounts/users/fetchDetail/rejected",
                    "accounts/users/create/rejected",
                    "accounts/users/update/rejected",
                    "accounts/users/delete/rejected",
                    "accounts/users/activate/rejected",
                    "accounts/users/deactivate/rejected",
                    "accounts/profile/fetch/rejected",
                    "accounts/profile/update/rejected",
                    "accounts/profile/uploadAvatar/rejected",
                    "accounts/profile/removeAvatar/rejected",
                    "accounts/preferences/fetch/rejected",
                    "accounts/preferences/update/rejected",
                    "accounts/preferences/reset/rejected",
                    "accounts/sessions/fetchList/rejected",
                    "accounts/sessions/revoke/rejected",
                    "accounts/sessions/revokeAll/rejected",
                    "accounts/mfa/fetchList/rejected",
                    "accounts/mfa/enroll/rejected",
                    "accounts/mfa/confirm/rejected",
                    "accounts/mfa/disable/rejected",
                    "accounts/mfa/removeDevice/rejected",
                    "accounts/apiKeys/fetchList/rejected",
                    "accounts/apiKeys/create/rejected",
                    "accounts/apiKeys/revoke/rejected",
                    "accounts/roles/fetchList/rejected",
                    "accounts/roles/create/rejected",
                    "accounts/roles/update/rejected",
                    "accounts/roles/delete/rejected",
                    "accounts/permissions/fetchList/rejected",
                    "accounts/invitations/send/rejected",
                    "accounts/invitations/accept/rejected",
                    "accounts/invitations/revoke/rejected",
                ],
                ignoredPaths: [
                    "accounts.auth.error",
                    "accounts.users.error",
                    "accounts.profile.error",
                    "accounts.preferences.error",
                    "accounts.sessions.error",
                    "accounts.mfa.error",
                    "accounts.apiKeys.error",
                    "accounts.roles.error",
                    "accounts.permissions.error",
                    "accounts.invitations.error",
                ],
            },
        })
            .prepend(syncMiddleware)
            .prepend(tenantListenerMiddleware.middleware)
            .concat(authMiddleware)
            .concat(errorMiddleware)
            .concat(warehouseMiddleware)
});

setUnauthorizedDispatcher(store.dispatch);