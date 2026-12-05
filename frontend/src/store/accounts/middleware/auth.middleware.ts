import { isAnyOf, type Middleware } from "@reduxjs/toolkit";
import { ACCOUNTS_STORAGE_KEYS } from "@/constants/api/accounts";
import { secureStorage } from "@/services/security/storage";
import type { AuthScope, AuthTokens, User } from "@/types/accounts";
import {
    clearAuthData,
    loginThunk,
    logoutThunk,
    platformLoginThunk,
    platformLogoutThunk,
    restoreAuthThunk,
    verifyMfaThunk,
    verifyPlatformMfaThunk,
} from "../slices/auth.slice";

const persistAuthScope = (authScope: AuthScope, tenantSlug?: string): void => {
    secureStorage.set(ACCOUNTS_STORAGE_KEYS.authScope, authScope, { persistent: true });
    if (authScope === "tenant" && tenantSlug) {
        secureStorage.set(ACCOUNTS_STORAGE_KEYS.tenantSlug, tenantSlug, { persistent: true });
    } else {
        secureStorage.remove(ACCOUNTS_STORAGE_KEYS.tenantSlug, true);
    }
};

const persistAuthTokens = (user: User, tokens: AuthTokens): void => {
    secureStorage.set(ACCOUNTS_STORAGE_KEYS.accessToken, tokens.access, { persistent: false, ttlSeconds: tokens.expires_in });
    secureStorage.set(ACCOUNTS_STORAGE_KEYS.expiresIn, tokens.expires_in, { persistent: false });
    secureStorage.set(ACCOUNTS_STORAGE_KEYS.refreshToken, tokens.refresh, { persistent: true });
    secureStorage.set(ACCOUNTS_STORAGE_KEYS.currentUser, user, { persistent: true });
};

const clearStoredAuth = (): void => {
    secureStorage.remove(ACCOUNTS_STORAGE_KEYS.accessToken);
    secureStorage.remove(ACCOUNTS_STORAGE_KEYS.expiresIn);
    secureStorage.remove(ACCOUNTS_STORAGE_KEYS.refreshToken, true);
    secureStorage.remove(ACCOUNTS_STORAGE_KEYS.tenantSlug, true);
    secureStorage.remove(ACCOUNTS_STORAGE_KEYS.authScope, true);
    secureStorage.remove(ACCOUNTS_STORAGE_KEYS.mfaToken);
    secureStorage.remove(ACCOUNTS_STORAGE_KEYS.currentUser, true);
    secureStorage.remove(ACCOUNTS_STORAGE_KEYS.sessionId);
};

const clearStoredSessionCredentials = (): void => {
    secureStorage.remove(ACCOUNTS_STORAGE_KEYS.accessToken);
    secureStorage.remove(ACCOUNTS_STORAGE_KEYS.expiresIn);
    secureStorage.remove(ACCOUNTS_STORAGE_KEYS.refreshToken, true);
    secureStorage.remove(ACCOUNTS_STORAGE_KEYS.currentUser, true);
    secureStorage.remove(ACCOUNTS_STORAGE_KEYS.sessionId);
};

export const authMiddleware: Middleware = (_store) => (next) => (action: any) => {
    const result = next(action);

    if (restoreAuthThunk.fulfilled.match(action) && action.payload) {
        persistAuthTokens(action.payload.user, action.payload.tokens);
        persistAuthScope(action.payload.authScope, action.payload.tenantSlug ?? undefined);
    }

    if (loginThunk.fulfilled.match(action)) {
        if (action.payload.mfa_required) clearStoredSessionCredentials();
        persistAuthScope("tenant", action.meta.arg.tenantSlug);
        if (!action.payload.mfa_required) {
            persistAuthTokens(action.payload.user, action.payload.tokens);
        }
    }

    if (platformLoginThunk.fulfilled.match(action)) {
        if (action.payload.mfa_required) clearStoredSessionCredentials();
        persistAuthScope("platform");
        if (!action.payload.mfa_required) {
            persistAuthTokens(action.payload.user, action.payload.tokens);
        }
    }

    if (verifyMfaThunk.fulfilled.match(action)) {
        persistAuthTokens(action.payload.user, action.payload.tokens);
        persistAuthScope("tenant", action.meta.arg.tenantSlug);
    }

    if (verifyPlatformMfaThunk.fulfilled.match(action)) {
        persistAuthTokens(action.payload.user, action.payload.tokens);
        persistAuthScope("platform");
    }

    if (isAnyOf(
        logoutThunk.fulfilled,
        logoutThunk.rejected,
        platformLogoutThunk.fulfilled,
        platformLogoutThunk.rejected,
        clearAuthData,
    )(action)) {
        clearStoredAuth();
    }

    return result;
};
