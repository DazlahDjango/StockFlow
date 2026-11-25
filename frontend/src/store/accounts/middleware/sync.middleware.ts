import type { Middleware } from "@reduxjs/toolkit";
import { secureStorage } from "@/services/security/storage";
import { ACCOUNTS_STORAGE_KEYS } from "@/constants/api/accounts";
import { setAuthData, clearAuthData } from "../slices/auth.slice";

export const syncMiddleware: Middleware = (store) => (next) => {
    // Set up a listener for the axios interceptor to notify Redux of background refreshes
    if (typeof window !== "undefined") {
        window.addEventListener("auth:token_refreshed", (event: Event) => {
            const customEvent = event as CustomEvent<{ access: string; refresh: string; expires_in: number }>;
            if (customEvent.detail) {
                // Redux state update if necessary (though selectors usually read from tokens)
                // The middleware primarily ensures we don't lose the session on multiple tabs.
            }
        });

        window.addEventListener("auth:session_expired", () => {
            // Axios interceptor determined the refresh token is dead. Force logout.
            store.dispatch(clearAuthData());
        });
    }

    return (action) => next(action);
};