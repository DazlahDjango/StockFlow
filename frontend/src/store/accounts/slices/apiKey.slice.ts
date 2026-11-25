import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { apiKeyService } from "@/services/accounts/apiKey.service";
import { ApiError } from "@/services/accounts";
import type { APIKeyCreatePayload } from "@/types/accounts";
import type { AccountsState } from "../types";

type ApiKeySliceState = AccountsState["apiKeys"];

const initialState: ApiKeySliceState = { items: [], pagination: {}, entity: null, loading: false, submitting: false, error: null, lastUpdated: null };

export const fetchApiKeysThunk = createAsyncThunk(
    "accounts/apiKeys/fetchList",
    async ({ tenantSlug }: { tenantSlug: string }, { rejectWithValue }) => {
        try { return await apiKeyService.list(tenantSlug); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const createApiKeyThunk = createAsyncThunk(
    "accounts/apiKeys/create",
    async ({ tenantSlug, payload }: { tenantSlug: string; payload: APIKeyCreatePayload }, { rejectWithValue }) => {
        try { return await apiKeyService.createKey(tenantSlug, payload); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const revokeApiKeyThunk = createAsyncThunk(
    "accounts/apiKeys/revoke",
    async ({ tenantSlug, keyId }: { tenantSlug: string; keyId: string }, { rejectWithValue }) => {
        try { await apiKeyService.revoke(tenantSlug, keyId); return keyId; }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

const apiKeySlice = createSlice({
    name: "accounts/apiKeys",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder.addCase(fetchApiKeysThunk.pending, (s) => { s.loading = true; s.error = null; });
        builder.addCase(fetchApiKeysThunk.fulfilled, (s, a) => { s.loading = false; s.items = a.payload.items; s.pagination = a.payload.pagination; });
        builder.addCase(fetchApiKeysThunk.rejected, (s, a) => { s.loading = false; s.error = a.payload; });

        builder.addCase(revokeApiKeyThunk.fulfilled, (s, a) => {
            const key = s.items.find((k) => k.id === a.payload);
            if (key) key.status = "revoked";
        });
    },
});

export const apiKeyReducer = apiKeySlice.reducer;