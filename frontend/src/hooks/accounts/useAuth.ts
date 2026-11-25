import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store";
import {
    loginThunk,
    logoutThunk,
    verifyMfaThunk,
    selectCurrentUser,
    selectIsAuthenticated,
    selectAuthError,
    selectIsMfaPending,
    clearAuthError
} from "@/store/accounts";
import type { LoginPayload, MfaVerifyPayload } from "@/types/accounts";

export const useAuth = () => {
    const dispatch = useAppDispatch();

    const user = useAppSelector(selectCurrentUser);
    const isAuthenticated = useAppSelector(selectIsAuthenticated);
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

    const logout = useCallback((tenantSlug: string, allSessions = false) => {
        return dispatch(logoutThunk({ tenantSlug, allSessions })).unwrap();
    }, [dispatch]);

    const clearError = useCallback(() => {
        dispatch(clearAuthError());
    }, [dispatch]);

    return {
        user,
        isAuthenticated,
        isMfaPending,
        loading,
        submitting,
        error,
        login,
        verifyMfa,
        logout,
        clearError,
    };
};

export default useAuth;