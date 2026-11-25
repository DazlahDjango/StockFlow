import { isAnyOf, type Middleware } from "@reduxjs/toolkit";
import { secureStorage } from "@/services/security/storage";
import { ACCOUNTS_STORAGE_KEYS } from "@/constants/api/accounts";
import { loginThunk, verifyMfaThunk, logoutThunk, clearAuthData, setAuthData } from "../slices/auth.slice";
import type { RootState } from "@/store";

export const authMiddleware: Middleware = (store) => (next) => (action: any) => {
    const result = next(action);

    // 1. Handle successful login (when MFA is NOT required)
    if (loginThunk.fulfilled.match(action)) {
        if (!action.payload.mfa_required) {
            const { user, tokens } = action.payload;
            secureStorage.set(ACCOUNTS_STORAGE_KEYS.accessToken, tokens.access, { persistent: false, ttlSeconds: tokens.expires_in });
            secureStorage.set(ACCOUNTS_STORAGE_KEYS.refreshToken, tokens.refresh, { persistent: true });
            secureStorage.set(ACCOUNTS_STORAGE_KEYS.currentUser, user, { persistent: true });
        }
    }

    // 2. Handle successful MFA verification
    if (verifyMfaThunk.fulfilled.match(action)) {
        const { user, tokens } = action.payload;
        secureStorage.set(ACCOUNTS_STORAGE_KEYS.accessToken, tokens.access, { persistent: false, ttlSeconds: tokens.expires_in });
        secureStorage.set(ACCOUNTS_STORAGE_KEYS.refreshToken, tokens.refresh, { persistent: true });
        secureStorage.set(ACCOUNTS_STORAGE_KEYS.currentUser, user, { persistent: true });
    }

    // 3. Handle logout
    if (isAnyOf(logoutThunk.fulfilled, logoutThunk.rejected, clearAuthData)(action)) {
        secureStorage.remove(ACCOUNTS_STORAGE_KEYS.accessToken);
        secureStorage.remove(ACCOUNTS_STORAGE_KEYS.refreshToken);
        secureStorage.remove(ACCOUNTS_STORAGE_KEYS.mfaToken);
        secureStorage.remove(ACCOUNTS_STORAGE_KEYS.currentUser);
        secureStorage.remove(ACCOUNTS_STORAGE_KEYS.sessionId);
    }

    return result;
};