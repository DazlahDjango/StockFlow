import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { permissionService } from "@/services/accounts/permission.service";
import { ApiError } from "@/services/accounts";
import type { AccountsState } from "../types";

type PermissionSliceState = AccountsState["permissions"];

const initialState: PermissionSliceState = { items: [], pagination: {}, entity: null, loading: false, submitting: false, error: null, lastUpdated: null };

export const fetchPermissionsThunk = createAsyncThunk(
    "accounts/permissions/fetchList",
    async ({ tenantSlug }: { tenantSlug: string }, { rejectWithValue }) => {
        try { return await permissionService.list(tenantSlug); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

const permissionSlice = createSlice({
    name: "accounts/permissions",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder.addCase(fetchPermissionsThunk.pending, (s) => { s.loading = true; s.error = null; });
        builder.addCase(fetchPermissionsThunk.fulfilled, (s, a) => { s.loading = false; s.items = a.payload.items; s.pagination = a.payload.pagination; });
        builder.addCase(fetchPermissionsThunk.rejected, (s, a) => { s.loading = false; s.error = a.payload; });
    },
});

export const permissionReducer = permissionSlice.reducer;