import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { userService } from "@/services/accounts/user.service";
import { ApiError } from "@/services/accounts";
import type { User, UserCreatePayload, UserUpdatePayload, UserListParams } from "@/types/accounts";
import type { AccountsState } from "../types";

type UserSliceState = AccountsState["users"];

const initialState: UserSliceState = {
    items: [],
    pagination: {},
    entity: null,
    loading: false,
    submitting: false,
    error: null,
    lastUpdated: null,
};

export const fetchUsersThunk = createAsyncThunk(
    "accounts/users/fetchList",
    async ({ tenantSlug, params }: { tenantSlug: string; params?: UserListParams }, { rejectWithValue }) => {
        try { return await userService.list(tenantSlug, params); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const fetchUserThunk = createAsyncThunk(
    "accounts/users/fetchDetail",
    async ({ tenantSlug, userId }: { tenantSlug: string; userId: string }, { rejectWithValue }) => {
        try { return await userService.get(tenantSlug, userId); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const createUserThunk = createAsyncThunk(
    "accounts/users/create",
    async ({ tenantSlug, payload }: { tenantSlug: string; payload: UserCreatePayload }, { rejectWithValue }) => {
        try { return await userService.createUser(tenantSlug, payload); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const updateUserThunk = createAsyncThunk(
    "accounts/users/update",
    async ({ tenantSlug, userId, payload }: { tenantSlug: string; userId: string; payload: Partial<UserUpdatePayload> }, { rejectWithValue }) => {
        try { return await userService.patch(tenantSlug, userId, payload); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const deleteUserThunk = createAsyncThunk(
    "accounts/users/delete",
    async ({ tenantSlug, userId }: { tenantSlug: string; userId: string }, { rejectWithValue }) => {
        try { await userService.delete(tenantSlug, userId); return userId; }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const activateUserThunk = createAsyncThunk(
    "accounts/users/activate",
    async ({ tenantSlug, userId }: { tenantSlug: string; userId: string }, { rejectWithValue }) => {
        try { return await userService.activate(tenantSlug, userId); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const deactivateUserThunk = createAsyncThunk(
    "accounts/users/deactivate",
    async ({ tenantSlug, userId }: { tenantSlug: string; userId: string }, { rejectWithValue }) => {
        try { return await userService.deactivate(tenantSlug, userId); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

const userSlice = createSlice({
    name: "accounts/users",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder.addCase(fetchUsersThunk.pending, (s) => { s.loading = true; s.error = null; });
        builder.addCase(fetchUsersThunk.fulfilled, (s, a) => { s.loading = false; s.items = a.payload.items; s.pagination = a.payload.pagination; s.lastUpdated = Date.now(); });
        builder.addCase(fetchUsersThunk.rejected, (s, a) => { s.loading = false; s.error = a.payload; });

        builder.addCase(fetchUserThunk.fulfilled, (s, a) => { s.entity = a.payload; });

        builder.addCase(createUserThunk.pending, (s) => { s.submitting = true; s.error = null; });
        builder.addCase(createUserThunk.fulfilled, (s, a) => { s.submitting = false; s.items.unshift(a.payload.user); });
        builder.addCase(createUserThunk.rejected, (s, a) => { s.submitting = false; s.error = a.payload; });

        builder.addCase(updateUserThunk.fulfilled, (s, a) => {
            const idx = s.items.findIndex((u) => u.id === a.payload.id);
            if (idx >= 0) s.items[idx] = a.payload;
            if (s.entity?.id === a.payload.id) s.entity = a.payload;
        });

        builder.addCase(deleteUserThunk.fulfilled, (s, a) => {
            s.items = s.items.filter((u) => u.id !== a.payload);
            if (s.entity?.id === a.payload) s.entity = null;
        });

        builder.addCase(activateUserThunk.fulfilled, (s, a) => {
            const idx = s.items.findIndex((u) => u.id === a.payload.id);
            if (idx >= 0) s.items[idx] = a.payload;
            if (s.entity?.id === a.payload.id) s.entity = a.payload;
        });

        builder.addCase(deactivateUserThunk.fulfilled, (s, a) => {
            const idx = s.items.findIndex((u) => u.id === a.payload.id);
            if (idx >= 0) s.items[idx] = a.payload;
            if (s.entity?.id === a.payload.id) s.entity = a.payload;
        });
    },
});

export const userReducer = userSlice.reducer;