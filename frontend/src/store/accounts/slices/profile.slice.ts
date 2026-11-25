import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { profileService } from "@/services/accounts/profile.service";
import { ApiError } from "@/services/accounts";
import type { UserProfileUpdatePayload } from "@/types/accounts";
import type { AccountsState } from "../types";

type ProfileSliceState = AccountsState["profile"];

const initialState: ProfileSliceState = { entity: null, loading: false, submitting: false, error: null, lastUpdated: null };

export const fetchProfileThunk = createAsyncThunk(
    "accounts/profile/fetch",
    async ({ tenantSlug }: { tenantSlug: string }, { rejectWithValue }) => {
        try { return await profileService.getMe(tenantSlug); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const updateProfileThunk = createAsyncThunk(
    "accounts/profile/update",
    async ({ tenantSlug, payload }: { tenantSlug: string; payload: UserProfileUpdatePayload }, { rejectWithValue }) => {
        try { return await profileService.updateMe(tenantSlug, payload); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const uploadAvatarThunk = createAsyncThunk(
    "accounts/profile/uploadAvatar",
    async ({ tenantSlug, file }: { tenantSlug: string; file: File }, { rejectWithValue }) => {
        try { return await profileService.uploadAvatar(tenantSlug, file); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const removeAvatarThunk = createAsyncThunk(
    "accounts/profile/removeAvatar",
    async ({ tenantSlug }: { tenantSlug: string }, { rejectWithValue }) => {
        try { await profileService.removeAvatar(tenantSlug); return true; }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

const profileSlice = createSlice({
    name: "accounts/profile",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder.addCase(fetchProfileThunk.pending, (s) => { s.loading = true; s.error = null; });
        builder.addCase(fetchProfileThunk.fulfilled, (s, a) => { s.loading = false; s.entity = a.payload; });
        builder.addCase(fetchProfileThunk.rejected, (s, a) => { s.loading = false; s.error = a.payload; });

        builder.addCase(updateProfileThunk.pending, (s) => { s.submitting = true; });
        builder.addCase(updateProfileThunk.fulfilled, (s, a) => { s.submitting = false; s.entity = a.payload; });
        builder.addCase(updateProfileThunk.rejected, (s, a) => { s.submitting = false; s.error = a.payload; });

        builder.addCase(uploadAvatarThunk.fulfilled, (s, a) => {
            if (s.entity) s.entity.avatar_url = a.payload.avatar_url;
        });
        builder.addCase(removeAvatarThunk.fulfilled, (s) => {
            if (s.entity) s.entity.avatar_url = "";
        });
    },
});

export const profileReducer = profileSlice.reducer;