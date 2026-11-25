import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { sessionService } from "@/services/accounts/session.service";
import { ApiError } from "@/services/accounts";
import type { SessionListParams } from "@/types/accounts";
import type { AccountsState } from "../types";

type SessionSliceState = AccountsState["sessions"];

const initialState: SessionSliceState = { items: [], pagination: {}, entity: null, loading: false, submitting: false, error: null, lastUpdated: null };

export const fetchSessionsThunk = createAsyncThunk(
    "accounts/sessions/fetchList",
    async ({ tenantSlug, params }: { tenantSlug: string; params?: SessionListParams }, { rejectWithValue }) => {
        try { return await sessionService.list(tenantSlug, params); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const revokeSessionThunk = createAsyncThunk(
    "accounts/sessions/revoke",
    async ({ tenantSlug, sessionId }: { tenantSlug: string; sessionId: string }, { rejectWithValue }) => {
        try { await sessionService.revoke(tenantSlug, sessionId); return sessionId; }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const revokeAllSessionsThunk = createAsyncThunk(
    "accounts/sessions/revokeAll",
    async ({ tenantSlug }: { tenantSlug: string }, { rejectWithValue }) => {
        try { return await sessionService.revokeAllMine(tenantSlug); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

const sessionSlice = createSlice({
    name: "accounts/sessions",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder.addCase(fetchSessionsThunk.pending, (s) => { s.loading = true; s.error = null; });
        builder.addCase(fetchSessionsThunk.fulfilled, (s, a) => { s.loading = false; s.items = a.payload.items; s.pagination = a.payload.pagination; });
        builder.addCase(fetchSessionsThunk.rejected, (s, a) => { s.loading = false; s.error = a.payload; });

        builder.addCase(revokeSessionThunk.fulfilled, (s, a) => { s.items = s.items.filter((x) => x.id !== a.payload); });
        builder.addCase(revokeAllSessionsThunk.fulfilled, (s) => { s.items = s.items.filter((x) => x.is_current); }); // Keep only current
    },
});

export const sessionReducer = sessionSlice.reducer;