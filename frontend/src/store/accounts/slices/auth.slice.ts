import { createSlice, createAsyncThunk, type PayloadAction } from "@reduxjs/toolkit";
import { authService } from "@/services/accounts/auth.service";
import { ApiError } from "@/services/accounts";
import type { LoginPayload, User, AuthTokens, MfaVerifyPayload } from "@/types/accounts";
import type { RootState } from "@/store";
import type { AuthState } from "../types";

const initialState: AuthState = {
    user: null,
    tokens: null,
    loading: false,
    submitting: false,
    error: null,
    mfaRequired: false,
    mfaToken: null,
};

export const loginThunk = createAsyncThunk(
    "accounts/auth/login",
    async ({ tenantSlug, payload }: { tenantSlug: string; payload: LoginPayload }, { rejectWithValue }) => {
        try {
            const response = await authService.login(tenantSlug, payload);
            return response;
        } catch (error) {
            return rejectWithValue(ApiError.fromUnknown(error));
        }
    }
);

export const verifyMfaThunk = createAsyncThunk(
    "accounts/auth/verifyMfa",
    async ({ tenantSlug, payload }: { tenantSlug: string; payload: MfaVerifyPayload }, { rejectWithValue }) => {
        try {
            const response = await authService.verifyMfa(tenantSlug, payload);
            return response;
        } catch (error) {
            return rejectWithValue(ApiError.fromUnknown(error));
        }
    }
);

export const logoutThunk = createAsyncThunk(
    "accounts/auth/logout",
    async ({ tenantSlug, allSessions }: { tenantSlug: string; allSessions?: boolean }, { rejectWithValue }) => {
        try {
            await authService.logout(tenantSlug, { all_sessions: allSessions });
            return true;
        } catch (error) {
            return rejectWithValue(ApiError.fromUnknown(error));
        }
    }
);

const authSlice = createSlice({
    name: "accounts/auth",
    initialState,
    reducers: {
        setAuthData: (state, action: PayloadAction<{ user: User; tokens: AuthTokens }>) => {
            state.user = action.payload.user;
            state.tokens = action.payload.tokens;
            state.mfaRequired = false;
            state.mfaToken = null;
            state.error = null;
        },
        clearAuthData: (state) => {
            state.user = null;
            state.tokens = null;
            state.mfaRequired = false;
            state.mfaToken = null;
            state.error = null;
        },
        clearAuthError: (state) => {
            state.error = null;
        }
    },
    extraReducers: (builder) => {
        // LOGIN
        builder.addCase(loginThunk.pending, (state) => { state.submitting = true; state.error = null; });
        builder.addCase(loginThunk.fulfilled, (state, action) => {
            state.submitting = false;
            if (action.payload.mfa_required) {
                state.mfaRequired = true;
                state.mfaToken = action.payload.mfa_token;
            } else {
                state.user = action.payload.user;
                state.tokens = action.payload.tokens;
            }
        });
        builder.addCase(loginThunk.rejected, (state, action) => {
            state.submitting = false;
            state.error = action.payload;
        });

        // VERIFY MFA
        builder.addCase(verifyMfaThunk.pending, (state) => { state.submitting = true; state.error = null; });
        builder.addCase(verifyMfaThunk.fulfilled, (state, action) => {
            state.submitting = false;
            state.user = action.payload.user;
            state.tokens = action.payload.tokens;
            state.mfaRequired = false;
            state.mfaToken = null;
        });
        builder.addCase(verifyMfaThunk.rejected, (state, action) => {
            state.submitting = false;
            state.error = action.payload;
        });

        // LOGOUT
        builder.addCase(logoutThunk.fulfilled, (state) => {
            state.user = null;
            state.tokens = null;
            state.mfaRequired = false;
            state.mfaToken = null;
        });
    },
});

export const { setAuthData, clearAuthData, clearAuthError } = authSlice.actions;
export const authReducer = authSlice.reducer;