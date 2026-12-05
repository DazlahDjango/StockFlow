import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store";
import {
    loginThunk,
    logoutThunk,
    platformLoginThunk,
    platformLogoutThunk,
    verifyMfaThunk,
    verifyPlatformMfaThunk,
    selectCurrentUser,
    selectIsAuthenticated,
    selectAuthScope,
    selectAuthTenantSlug,
    selectAuthError,
    selectIsMfaPending,
    clearAuthError
} from "@/store/accounts";
import type { LoginPayload, MfaVerifyPayload } from "@/types/accounts";

export const useAuth = () => {
    const dispatch = useAppDispatch();

    const user = useAppSelector(selectCurrentUser);
    const isAuthenticated = useAppSelector(selectIsAuthenticated);
    const authScope = useAppSelector(selectAuthScope);
    const tenantSlug = useAppSelector(selectAuthTenantSlug);
    const isMfaPending = useAppSelector(selectIsMfaPending);
    const error = useAppSelector(selectAuthError);
    const loading = useAppSelector((state) => state.accounts.auth.loading);
    const submitting = useAppSelector((state) => state.accounts.auth.submitting);

    const login = useCallback((tenantSlug: string, payload: LoginPayload) => {
        return dispatch(loginThunk({ tenantSlug, payload })).unwrap();
    }, [dispatch]);

    const verifyMfa = useCallback((tenantSlug: string, payload: MfaVerifyPayload) => {
        return dispatch(verifyMfaThunk({ tenantSlug, payload })).unwrap();
    }, [dispatch]);

    const platformLogin = useCallback((payload: LoginPayload) => {
        return dispatch(platformLoginThunk({ payload })).unwrap();
    }, [dispatch]);

    const verifyPlatformMfa = useCallback((payload: MfaVerifyPayload) => {
        return dispatch(verifyPlatformMfaThunk({ payload })).unwrap();
    }, [dispatch]);

    const logout = useCallback((requestedTenantSlug?: string, allSessions = false) => {
        if (authScope === "platform") {
            return dispatch(platformLogoutThunk({ allSessions })).unwrap();
        }
        const activeTenantSlug = requestedTenantSlug ?? tenantSlug;
        if (!activeTenantSlug) {
            throw new Error("A tenant slug is required to log out of a tenant session.");
        }
        return dispatch(logoutThunk({ tenantSlug: activeTenantSlug, allSessions })).unwrap();
    }, [authScope, dispatch, tenantSlug]);

    const clearError = useCallback(() => {
        dispatch(clearAuthError());
    }, [dispatch]);

    return {
        user,
        isAuthenticated,
        authScope,
        tenantSlug,
        isMfaPending,
        loading,
        submitting,
        error,
        login,
        verifyMfa,
        platformLogin,
        verifyPlatformMfa,
        logout,
        clearError,
    };
};

export default useAuth;