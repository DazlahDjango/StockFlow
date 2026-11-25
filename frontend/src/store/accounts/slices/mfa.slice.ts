import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { mfaService } from "@/services/accounts/mfa.service";
import { ApiError } from "@/services/accounts";
import type { MFAEnrollStartPayload, MFAEnrollConfirmPayload, MFADisablePayload } from "@/types/accounts";
import type { AccountsState } from "../types";

type MfaSliceState = AccountsState["mfa"];

const initialState: MfaSliceState = { items: [], pagination: {}, entity: null, loading: false, submitting: false, error: null, lastUpdated: null };

export const fetchMfaDevicesThunk = createAsyncThunk(
    "accounts/mfa/fetchList",
    async ({ tenantSlug }: { tenantSlug: string }, { rejectWithValue }) => {
        try { return await mfaService.list(tenantSlug); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const enrollMfaThunk = createAsyncThunk(
    "accounts/mfa/enroll",
    async ({ tenantSlug, payload }: { tenantSlug: string; payload: MFAEnrollStartPayload }, { rejectWithValue }) => {
        try { return await mfaService.enroll(tenantSlug, payload); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const confirmMfaThunk = createAsyncThunk(
    "accounts/mfa/confirm",
    async ({ tenantSlug, payload }: { tenantSlug: string; payload: MFAEnrollConfirmPayload }, { rejectWithValue }) => {
        try { return await mfaService.confirm(tenantSlug, payload); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const disableMfaThunk = createAsyncThunk(
    "accounts/mfa/disable",
    async ({ tenantSlug, payload }: { tenantSlug: string; payload: MFADisablePayload }, { rejectWithValue }) => {
        try { return await mfaService.disable(tenantSlug, payload); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const removeMfaDeviceThunk = createAsyncThunk(
    "accounts/mfa/removeDevice",
    async ({ tenantSlug, deviceId }: { tenantSlug: string; deviceId: string }, { rejectWithValue }) => {
        try { return await mfaService.removeDevice(tenantSlug, deviceId); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

const mfaSlice = createSlice({
    name: "accounts/mfa",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder.addCase(fetchMfaDevicesThunk.pending, (s) => { s.loading = true; s.error = null; });
        builder.addCase(fetchMfaDevicesThunk.fulfilled, (s, a) => { s.loading = false; s.items = a.payload.items; s.pagination = a.payload.pagination; });
        builder.addCase(fetchMfaDevicesThunk.rejected, (s, a) => { s.loading = false; s.error = a.payload; });

        builder.addCase(disableMfaThunk.fulfilled, (s) => { s.items = []; });

        builder.addCase(removeMfaDeviceThunk.fulfilled, (s, a) => {
            s.items = s.items.filter((d) => d.id !== a.meta.arg.deviceId);
        });
    },
});

export const mfaReducer = mfaSlice.reducer;