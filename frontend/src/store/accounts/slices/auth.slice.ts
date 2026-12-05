import { createSlice, createAsyncThunk, type PayloadAction } from "@reduxjs/toolkit";
import { authService } from "@/services/accounts/auth.service";
import { ApiError } from "@/services/accounts";
import { ACCOUNTS_STORAGE_KEYS } from "@/constants/api/accounts";
import { secureStorage } from "@/services/security/storage";
import type { AuthScope, LoginPayload, User, AuthTokens, MfaVerifyPayload } from "@/types/accounts";
import type { AuthState } from "../types";

const initialState: AuthState = {
    user: null,
    tokens: null,
    authScope: null,
    tenantSlug: null,
    initialized: false,
    loading: false,
    submitting: false,
    error: null,
    mfaRequired: false,
    mfaToken: null,
};

interface RestoredAuth {
    user: User;
    tokens: AuthTokens;
    authScope: AuthScope;
    tenantSlug: string | null;
}

const clearStoredAuth = async (): Promise<void> => {
    await Promise.all([
        secureStorage.remove(ACCOUNTS_STORAGE_KEYS.accessToken),
        secureStorage.remove(ACCOUNTS_STORAGE_KEYS.expiresIn),
        secureStorage.remove(ACCOUNTS_STORAGE_KEYS.refreshToken, true),
        secureStorage.remove(ACCOUNTS_STORAGE_KEYS.tenantSlug, true),
        secureStorage.remove(ACCOUNTS_STORAGE_KEYS.authScope, true),
        secureStorage.remove(ACCOUNTS_STORAGE_KEYS.mfaToken),
        secureStorage.remove(ACCOUNTS_STORAGE_KEYS.sessionId),
        secureStorage.remove(ACCOUNTS_STORAGE_KEYS.currentUser, true),
    ]);
};

export const restoreAuthThunk = createAsyncThunk<
    RestoredAuth | null,
    void,
    { rejectValue: ApiError }
>("accounts/auth/restore", async (_, { rejectWithValue }) => {
    try {
        const [user, access, refresh, expiresIn, storedScope, tenantSlug] = await Promise.all([
            secureStorage.get<User>(ACCOUNTS_STORAGE_KEYS.currentUser, true),
            secureStorage.get<string>(ACCOUNTS_STORAGE_KEYS.accessToken),
            secureStorage.get<string>(ACCOUNTS_STORAGE_KEYS.refreshToken, true),
            secureStorage.get<number>(ACCOUNTS_STORAGE_KEYS.expiresIn),
            secureStorage.get<AuthScope>(ACCOUNTS_STORAGE_KEYS.authScope, true),
            secureStorage.get<string>(ACCOUNTS_STORAGE_KEYS.tenantSlug, true),
        ]);
        const authScope = storedScope === "tenant" || storedScope === "platform" ? storedScope : null;

        if (!user || !refresh || !authScope || (authScope === "tenant" && !tenantSlug)) {
            await clearStoredAuth();
            return null;
        }

        let tokens: AuthTokens;
        if (access) {
            tokens = { access, refresh, token_type: "Bearer", expires_in: expiresIn ?? 0 };
        } else if (authScope === "platform") {
            tokens = (await authService.refreshPlatform({ refresh })).tokens;
        } else if (tenantSlug) {
            tokens = (await authService.refresh(tenantSlug, { refresh })).tokens;
        } else {
            await clearStoredAuth();
            return null;
        }

        return { user, tokens, authScope, tenantSlug: authScope === "tenant" ? tenantSlug : null };
    } catch (error) {
        const apiError = ApiError.fromUnknown(error);
        if ([400, 401, 403].includes(apiError.status)) {
            await clearStoredAuth();
        }
        return rejectWithValue(apiError);
    }
});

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

export const platformLoginThunk = createAsyncThunk(
    "accounts/auth/platformLogin",
    async ({ payload }: { payload: LoginPayload }, { rejectWithValue }) => {
        try {
            return await authService.loginPlatform(payload);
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

export const verifyPlatformMfaThunk = createAsyncThunk(
    "accounts/auth/verifyPlatformMfa",
    async ({ payload }: { payload: MfaVerifyPayload }, { rejectWithValue }) => {
        try {
            return await authService.verifyPlatformMfa(payload);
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

export const platformLogoutThunk = createAsyncThunk(
    "accounts/auth/platformLogout",
    async ({ allSessions }: { allSessions?: boolean } = {}, { rejectWithValue }) => {
        try {
            await authService.logoutPlatform({ all_sessions: allSessions });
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
        setAuthData: (state, action: PayloadAction<{ user: User; tokens: AuthTokens; authScope?: AuthScope; tenantSlug?: string }>) => {
            state.user = action.payload.user;
            state.tokens = action.payload.tokens;
            state.authScope = action.payload.authScope ?? "tenant";
            state.tenantSlug = state.authScope === "tenant" ? action.payload.tenantSlug ?? null : null;
            state.initialized = true;
            state.mfaRequired = false;
            state.mfaToken = null;
            state.error = null;
        },
        clearAuthData: (state) => {
            state.user = null;
            state.tokens = null;
            state.authScope = null;
            state.tenantSlug = null;
            state.mfaRequired = false;
            state.mfaToken = null;
            state.error = null;
        },
        clearAuthError: (state) => {
            state.error = null;
        }
    },
    extraReducers: (builder) => {
        builder.addCase(restoreAuthThunk.pending, (state) => {
            state.loading = true;
        });
        builder.addCase(restoreAuthThunk.fulfilled, (state, action) => {
            state.loading = false;
            state.initialized = true;
            state.error = null;
            if (action.payload) {
                state.user = action.payload.user;
                state.tokens = action.payload.tokens;
                state.authScope = action.payload.authScope;
                state.tenantSlug = action.payload.tenantSlug;
                state.mfaRequired = false;
                state.mfaToken = null;
            } else {
                state.user = null;
                state.tokens = null;
                state.authScope = null;
                state.tenantSlug = null;
                state.mfaRequired = false;
                state.mfaToken = null;
            }
        });
        builder.addCase(restoreAuthThunk.rejected, (state, action) => {
            state.loading = false;
            state.initialized = true;
            state.user = null;
            state.tokens = null;
            state.authScope = null;
            state.tenantSlug = null;
            state.error = action.payload;
        });

        // LOGIN
        builder.addCase(loginThunk.pending, (state) => { state.submitting = true; state.error = null; });
        builder.addCase(loginThunk.fulfilled, (state, action) => {
            state.submitting = false;
            state.initialized = true;
            state.authScope = "tenant";
            state.tenantSlug = action.meta.arg.tenantSlug;
            if (action.payload.mfa_required) {
                state.user = null;
                state.tokens = null;
                state.mfaRequired = true;
                state.mfaToken = action.payload.mfa_token;
            } else {
                state.user = action.payload.user;
                state.tokens = action.payload.tokens;
                state.mfaRequired = false;
                state.mfaToken = null;
            }
        });
        builder.addCase(loginThunk.rejected, (state, action) => {
            state.submitting = false;
            state.error = action.payload;
        });

        // PLATFORM LOGIN
        builder.addCase(platformLoginThunk.pending, (state) => { state.submitting = true; state.error = null; });
        builder.addCase(platformLoginThunk.fulfilled, (state, action) => {
            state.submitting = false;
            state.initialized = true;
            state.authScope = "platform";
            state.tenantSlug = null;
            if (action.payload.mfa_required) {
                state.user = null;
                state.tokens = null;
                state.mfaRequired = true;
                state.mfaToken = action.payload.mfa_token;
            } else {
                state.user = action.payload.user;
                state.tokens = action.payload.tokens;
                state.mfaRequired = false;
                state.mfaToken = null;
            }
        });
        builder.addCase(platformLoginThunk.rejected, (state, action) => {
            state.submitting = false;
            state.error = action.payload;
        });

        // VERIFY MFA
        builder.addCase(verifyMfaThunk.pending, (state) => { state.submitting = true; state.error = null; });
        builder.addCase(verifyMfaThunk.fulfilled, (state, action) => {
            state.submitting = false;
            state.authScope = "tenant";
            state.user = action.payload.user;
            state.tokens = action.payload.tokens;
            state.mfaRequired = false;
            state.mfaToken = null;
        });
        builder.addCase(verifyMfaThunk.rejected, (state, action) => {
            state.submitting = false;
            state.error = action.payload;
        });

        // VERIFY PLATFORM MFA
        builder.addCase(verifyPlatformMfaThunk.pending, (state) => { state.submitting = true; state.error = null; });
        builder.addCase(verifyPlatformMfaThunk.fulfilled, (state, action) => {
            state.submitting = false;
            state.initialized = true;
            state.user = action.payload.user;
            state.tokens = action.payload.tokens;
            state.authScope = "platform";
            state.tenantSlug = null;
            state.mfaRequired = false;
            state.mfaToken = null;
        });
        builder.addCase(verifyPlatformMfaThunk.rejected, (state, action) => {
            state.submitting = false;
            state.error = action.payload;
        });

        // LOGOUT
        builder.addCase(logoutThunk.fulfilled, (state) => {
            state.user = null;
            state.tokens = null;
            state.authScope = null;
            state.tenantSlug = null;
            state.mfaRequired = false;
            state.mfaToken = null;
        });
        builder.addCase(logoutThunk.rejected, (state) => {
            state.user = null;
            state.tokens = null;
            state.authScope = null;
            state.tenantSlug = null;
            state.mfaRequired = false;
            state.mfaToken = null;
        });
        builder.addCase(platformLogoutThunk.fulfilled, (state) => {
            state.user = null;
            state.tokens = null;
            state.authScope = null;
            state.tenantSlug = null;
            state.mfaRequired = false;
            state.mfaToken = null;
        });
        builder.addCase(platformLogoutThunk.rejected, (state) => {
            state.user = null;
            state.tokens = null;
            state.authScope = null;
            state.tenantSlug = null;
            state.mfaRequired = false;
            state.mfaToken = null;
        });
    },
});

export const { setAuthData, clearAuthData, clearAuthError } = authSlice.actions;
export const authReducer = authSlice.reducer;