import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { roleService } from "@/services/accounts/role.service";
import { ApiError } from "@/services/accounts";
import type { RoleCreatePayload, RoleUpdatePayload } from "@/types/accounts";
import type { AccountsState } from "../types";

type RoleSliceState = AccountsState["roles"];

const initialState: RoleSliceState = { items: [], pagination: {}, entity: null, loading: false, submitting: false, error: null, lastUpdated: null };

export const fetchRolesThunk = createAsyncThunk(
    "accounts/roles/fetchList",
    async ({ tenantSlug }: { tenantSlug: string }, { rejectWithValue }) => {
        try { return await roleService.list(tenantSlug); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const createRoleThunk = createAsyncThunk(
    "accounts/roles/create",
    async ({ tenantSlug, payload }: { tenantSlug: string; payload: RoleCreatePayload }, { rejectWithValue }) => {
        try { return await roleService.create(tenantSlug, payload); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const updateRoleThunk = createAsyncThunk(
    "accounts/roles/update",
    async ({ tenantSlug, roleId, payload }: { tenantSlug: string; roleId: string; payload: RoleUpdatePayload }, { rejectWithValue }) => {
        try { return await roleService.patch(tenantSlug, roleId, payload); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const deleteRoleThunk = createAsyncThunk(
    "accounts/roles/delete",
    async ({ tenantSlug, roleId }: { tenantSlug: string; roleId: string }, { rejectWithValue }) => {
        try { await roleService.delete(tenantSlug, roleId); return roleId; }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

const roleSlice = createSlice({
    name: "accounts/roles",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder.addCase(fetchRolesThunk.pending, (s) => { s.loading = true; s.error = null; });
        builder.addCase(fetchRolesThunk.fulfilled, (s, a) => { s.loading = false; s.items = a.payload.items; s.pagination = a.payload.pagination; });
        builder.addCase(fetchRolesThunk.rejected, (s, a) => { s.loading = false; s.error = a.payload; });

        builder.addCase(createRoleThunk.fulfilled, (s, a) => { s.items.unshift(a.payload); });
        builder.addCase(updateRoleThunk.fulfilled, (s, a) => {
            const idx = s.items.findIndex((r) => r.id === a.payload.id);
            if (idx >= 0) s.items[idx] = a.payload;
            if (s.entity?.id === a.payload.id) s.entity = a.payload;
        });
        builder.addCase(deleteRoleThunk.fulfilled, (s, a) => {
            s.items = s.items.filter((r) => r.id !== a.payload);
        });
    },
});

export const roleReducer = roleSlice.reducer;