import type { RootState } from "@/store";
import { selectLoading, selectSubmitting, selectError } from "./base.selectors";

// Base slice access
const selectAuthState = (state: RootState) => state.accounts.auth;

// Auth specific states
export const selectCurrentUser = (state: RootState) => selectAuthState(state).user;
export const selectIsAuthenticated = (state: RootState) => Boolean(selectAuthState(state).user && selectAuthState(state).tokens);
export const selectAuthTokens = (state: RootState) => selectAuthState(state).tokens;
export const selectAuthScope = (state: RootState) => selectAuthState(state).authScope;
export const selectAuthTenantSlug = (state: RootState) => selectAuthState(state).tenantSlug;
export const selectAuthInitialized = (state: RootState) => selectAuthState(state).initialized;
export const selectIsMfaPending = (state: RootState) => selectAuthState(state).mfaRequired;
export const selectMfaToken = (state: RootState) => selectAuthState(state).mfaToken;

// UI States
export const selectAuthLoading = (state: RootState) => selectLoading(selectAuthState(state));
export const selectAuthSubmitting = (state: RootState) => selectSubmitting(selectAuthState(state));
export const selectAuthError = (state: RootState) => selectError(selectAuthState(state));

// Derived
export const selectUserPermissions = (state: RootState) => selectCurrentUser(state)?.permissions ?? [];
export const selectHasPermission = (state: RootState, permission: string) => selectUserPermissions(state).includes(permission);